#!/usr/bin/env python3
"""
Deterministic ReAct Course & Wiki Analyzer for DSA_Master_Curriculum_v8.

Analyzes:
  1. Syllabus & coverage balance across DSA, LLD, HLD/System Design.
  2. Content structure, depth, and interview-readiness signals.
  3. Prose fluency for human learners (complete meaningful sentences vs fragments/telegraphic bullets).
  4. Technical jargon complexity & unglossed academic phrases.
  5. Wiki readiness (docs/index.html, docs/wiki-index.js, docs/pages/).

Zero-token, read-only, safe to run standalone or inside run_react_course_orchestrator.py.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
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
CODE_BLOCK_RE = re.compile(r"```.*?```", flags=re.DOTALL)
TABLE_LINE_RE = re.compile(r"^\s*\|.*\|\s*$")
HEADING_RE = re.compile(r"^\s*#{1,6}\s+")
BULLET_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+(.*)$")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")

# Heavy academic or unnecessarily intimidating jargon phrases (must be removed or decoded)
ACADEMIC_JARGON = [
    "governing mathematical invariant",
    "discard-safety axiom",
    "discard-safety proof",
    "monotonic boundary convergence",
    "optimal substructure theorem",
    "upper triangular n x n matrix",
    "algebraic symmetry",
    "process address space / ram model",
    "asymptotic upper bound",
    "bijective mapping",
    "isomorphic",
    "amortized potential method",
    "canonical homomorphism",
    "idempotent endomorphism",
    "combinatorial explosion theorem",
    "stochastic convergence",
    "lexicographical monotonicity",
    "strictly convex hull duality",
    "matroid",
    "hereditary property",
    "exchange lemma",
]

# Legitimate senior CS terms that should be explained/glossed when introduced
SENIOR_TERMS = [
    "invariant",
    "amortized",
    "monotonic",
    "topological",
    "backtracking",
    "memoization",
    "tabulation",
    "idempotency",
    "consistency",
    "partition",
    "quorum",
    "deadlock",
    "contention",
    "semaphore",
    "concurrency",
    "polymorphism",
    "encapsulation",
]

INDEX_NAMES = {
    "readme.md",
    "complete_syllabus.md",
    "complete_content_index.md",
    "senior_dsa_question_list.md",
    "start_here.md",
    "practice list.md",
    "top_10_company_high_roi_dsa_curriculum.md",
    "top_20_company_high_roi_dsa_curriculum.md",
    "faang_hld_syllabus.md",
    "master_80_20_roadmap.md",
    "dotnet_senior_product_ready_syllabus.md",
    "top_30_product_companies_lld_interview_guide.md",
    "top_leetcode_lld_questions.md",
    "paradigms_learning_progression_plan.md",
}

HOOK_CUES = re.compile(
    r"(analogy|think of|imagine|like a|real[- ]world|everyday|metaphor|picture this|hook)",
    re.IGNORECASE,
)
LADDER_CUES = re.compile(
    r"(naive|brute[- ]force|baseline|bottleneck|optimal|better approach|evolution)",
    re.IGNORECASE,
)
INTERVIEW_CUES = re.compile(
    r"(thinking out loud|what to say|clarif|edge[- ]case|dry[- ]run|follow[- ]up|curveball|red flag|senior signal)",
    re.IGNORECASE,
)
COMPLEXITY_CUES = re.compile(
    r"(time complexity|space complexity|auxiliary space|output space|big-o|o\(n|o\(1|o\(log|o\(v)",
    re.IGNORECASE,
)


def classify_track(rel_posix: str) -> str:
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
    return "root"


def is_single_language_companion(name_lower: str) -> str | None:
    if "extended_csharp" in name_lower:
        return "csharp"
    if "extended_python" in name_lower:
        return "python"
    return None


def strip_non_prose(text: str) -> tuple[list[str], list[str]]:
    """Return (prose_lines, bullet_texts) with code blocks, tables, and headings stripped."""
    without_code = CODE_BLOCK_RE.sub("", text)
    prose_lines: list[str] = []
    bullets: list[str] = []

    for raw in without_code.splitlines():
        line = raw.strip()
        if not line or line.startswith(">") or line.startswith("---") or line.startswith("==="):
            continue
        if HEADING_RE.match(line) or TABLE_LINE_RE.match(line):
            continue
        if line.startswith("![") or line.startswith("<"):
            continue
        m = BULLET_RE.match(line)
        if m:
            bullets.append(m.group(1).strip())
        else:
            prose_lines.append(line)
    return prose_lines, bullets


def analyze_prose(text: str) -> dict[str, Any]:
    prose_lines, bullets = strip_non_prose(text)
    prose_blob = " ".join(prose_lines)
    # Strip markdown links/formatting for fair word counting
    clean_blob = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", prose_blob)
    clean_blob = re.sub(r"[`*_~]+", "", clean_blob)

    raw_sentences = [s.strip() for s in SENTENCE_SPLIT_RE.split(clean_blob) if s.strip()]
    sentences = [s for s in raw_sentences if any(ch.isalpha() for ch in s)]

    word_counts = [len(s.split()) for s in sentences]
    total_sentences = len(sentences)
    avg_sentence_words = round(sum(word_counts) / total_sentences, 1) if total_sentences else 0.0
    short_fragments = sum(1 for c in word_counts if c < 5)
    fragment_ratio = round(short_fragments / total_sentences, 3) if total_sentences else 0.0
    very_long_sentences = sum(1 for c in word_counts if c > 35)

    telegraphic_bullets = 0
    for b in bullets:
        clean_b = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", b)
        clean_b = re.sub(r"[`*_~]+", "", clean_b).strip()
        words = clean_b.split()
        # A bullet is telegraphic if it is very short or lacks sentence-ending punctuation without a verb-ish length
        if len(words) < 7 or (len(words) < 12 and clean_b[-1:] not in ".!?"):
            telegraphic_bullets += 1
    bullet_fragment_ratio = round(telegraphic_bullets / len(bullets), 3) if bullets else 0.0

    # Simple prose score (1-5)
    prose_score = 5
    if total_sentences < 5:
        prose_score -= 2
    if fragment_ratio > 0.25:
        prose_score -= 1
    if bullet_fragment_ratio > 0.65 and len(bullets) >= 8:
        prose_score -= 1
    if avg_sentence_words > 30:
        prose_score -= 1
    prose_score = max(1, prose_score)

    return {
        "prose_sentences": total_sentences,
        "avg_sentence_words": avg_sentence_words,
        "short_fragment_ratio": fragment_ratio,
        "very_long_sentences": very_long_sentences,
        "bullet_count": len(bullets),
        "telegraphic_bullet_ratio": bullet_fragment_ratio,
        "prose_score": prose_score,
    }


def analyze_file(path: Path) -> dict[str, Any]:
    rel_posix = path.relative_to(REPO_ROOT).as_posix()
    track = classify_track(rel_posix)
    name_lower = path.name.lower()
    is_index = name_lower in INDEX_NAMES or name_lower.startswith("_")
    single_lang = is_single_language_companion(name_lower)
    is_visual_only = "visual_concepts" in name_lower

    text = path.read_text(encoding="utf-8", errors="ignore")
    text_lower = text.lower()
    words = len(text.split())

    if words < 250:
        depth_tier = "stub"
    elif words < 500:
        depth_tier = "brief"
    elif words < 1500:
        depth_tier = "solid"
    else:
        depth_tier = "comprehensive"

    prose = analyze_prose(text)

    academic_hits = [term for term in ACADEMIC_JARGON if term in text_lower]
    senior_hits = [term for term in SENIOR_TERMS if re.search(rf"\b{re.escape(term)}\b", text_lower)]
    jargon_density = round((len(academic_hits) + 0.5 * len(senior_hits)) / max(words / 1000.0, 0.25), 2)

    mermaid_count = text.count("```mermaid")
    box_chars = len(BOX_DRAWING_RE.findall(text))
    latex_hits = len(LATEX_RE.findall(text))
    csharp_blocks = len(re.findall(r"```(?:csharp|cs)\b", text))
    python_blocks = len(re.findall(r"```(?:python|py)\b", text))

    has_hook = bool(HOOK_CUES.search(text))
    has_ladder = bool(LADDER_CUES.search(text))
    has_interview_cues = bool(INTERVIEW_CUES.search(text))
    has_complexity = bool(COMPLEXITY_CUES.search(text))

    findings: list[dict[str, str]] = []
    if latex_hits > 0:
        findings.append({"priority": "P0", "category": "hygiene", "issue": f"{latex_hits} LaTeX directive(s) found."})
    if box_chars > 0:
        findings.append({"priority": "P0", "category": "visuals", "issue": f"{box_chars} box-drawing ASCII char(s) found."})
    if academic_hits:
        findings.append({
            "priority": "P1",
            "category": "jargon",
            "issue": f"Heavy academic jargon detected: {', '.join(academic_hits[:5])}.",
        })
    if not is_index and not is_visual_only:
        if depth_tier in {"stub", "brief"}:
            findings.append({"priority": "P1", "category": "depth", "issue": f"Content is {depth_tier} ({words} words)."})
        if prose["prose_score"] <= 3:
            findings.append({
                "priority": "P1",
                "category": "prose",
                "issue": (
                    f"Low prose fluency (score={prose['prose_score']}/5, "
                    f"sentences={prose['prose_sentences']}, "
                    f"fragment_ratio={prose['short_fragment_ratio']}, "
                    f"telegraphic_bullets={prose['telegraphic_bullet_ratio']})."
                ),
            })
        if not single_lang and mermaid_count == 0:
            findings.append({"priority": "P1", "category": "visuals", "issue": "No Mermaid diagram found."})
        if track in {"dsa", "lld"} and not single_lang:
            if csharp_blocks == 0 or python_blocks == 0:
                findings.append({
                    "priority": "P1",
                    "category": "code",
                    "issue": f"Missing dual-language code (C#={csharp_blocks}, Python={python_blocks}).",
                })
        if not has_hook:
            findings.append({"priority": "P2", "category": "engagement", "issue": "Missing everyday analogy / intuitive hook cue."})
        if track == "dsa" and not has_ladder:
            findings.append({"priority": "P2", "category": "structure", "issue": "Missing Naive -> Bottleneck -> Optimal progression cue."})
        if not has_interview_cues:
            findings.append({"priority": "P2", "category": "engagement", "issue": "Missing interview talk-track / edge-case / curveball cue."})
        if track == "dsa" and not has_complexity:
            findings.append({"priority": "P1", "category": "coverage", "issue": "Missing explicit complexity breakdown."})

    # Overall learner-readiness score (0-100)
    score = 100
    for f in findings:
        if f["priority"] == "P0":
            score -= 20
        elif f["priority"] == "P1":
            score -= 10
        else:
            score -= 4
    score = max(0, score)

    return {
        "path": rel_posix,
        "track": track,
        "is_index": is_index,
        "depth_tier": depth_tier,
        "words": words,
        "learner_score": score,
        "prose": prose,
        "jargon_density": jargon_density,
        "academic_jargon_hits": academic_hits,
        "mermaid_count": mermaid_count,
        "box_drawing_chars": box_chars,
        "latex_hits": latex_hits,
        "csharp_blocks": csharp_blocks,
        "python_blocks": python_blocks,
        "has_hook": has_hook,
        "has_ladder": has_ladder,
        "has_interview_cues": has_interview_cues,
        "has_complexity": has_complexity,
        "findings": findings,
    }


def analyze_wiki() -> dict[str, Any]:
    docs_dir = REPO_ROOT / "docs"
    index_html = docs_dir / "index.html"
    wiki_index = docs_dir / "wiki-index.js"
    pages_dir = docs_dir / "pages"
    build_script = REPO_ROOT / "scripts" / "build_wiki_data.py"

    page_json_count = len(list(pages_dir.glob("*.json"))) if pages_dir.exists() else 0
    page_js_count = len(list(pages_dir.glob("*.js"))) if pages_dir.exists() else 0
    html_text = index_html.read_text(encoding="utf-8", errors="ignore") if index_html.exists() else ""

    wiki_findings: list[dict[str, str]] = []
    if not wiki_index.exists():
        wiki_findings.append({"priority": "P0", "category": "wiki", "issue": "docs/wiki-index.js is missing; run scripts/build_wiki_data.py."})
    if page_json_count == 0:
        wiki_findings.append({"priority": "P0", "category": "wiki", "issue": "docs/pages/ has zero JSON payloads."})
    if "progress-bar" not in html_text and "progress-fill" not in html_text:
        wiki_findings.append({"priority": "P2", "category": "wiki", "issue": "No visible progress tracker in docs/index.html."})
    if "search-trigger" not in html_text:
        wiki_findings.append({"priority": "P2", "category": "wiki", "issue": "No search trigger found in docs/index.html."})

    return {
        "index_html_exists": index_html.exists(),
        "wiki_index_exists": wiki_index.exists(),
        "build_script_exists": build_script.exists(),
        "page_json_count": page_json_count,
        "page_js_count": page_js_count,
        "has_track_tabs": "track-tabs" in html_text,
        "has_progress_bar": "progress-fill" in html_text,
        "has_search": "search-trigger" in html_text,
        "has_toc": "toc-rail" in html_text,
        "has_theme_toggle": "theme-toggle" in html_text,
        "findings": wiki_findings,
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
        t = classify_track(p.relative_to(REPO_ROOT).as_posix())
        if track_filter != "all" and t != track_filter:
            continue
        if t == "root" and not single_path:
            # Include top-level syllabus/readme files in "all" analysis
            if p.name.lower() in INDEX_NAMES:
                results.append(p)
            continue
        results.append(p)
    return results


def build_summary(reports: list[dict[str, Any]], wiki: dict[str, Any]) -> dict[str, Any]:
    track_counts = Counter(r["track"] for r in reports)
    depth_counts = Counter(r["depth_tier"] for r in reports)
    priority_counts = Counter()
    category_counts = Counter()
    jargon_counter = Counter()

    for r in reports:
        for f in r["findings"]:
            priority_counts[f["priority"]] += 1
            category_counts[f["category"]] += 1
        for j in r["academic_jargon_hits"]:
            jargon_counter[j] += 1

    avg_score = round(sum(r["learner_score"] for r in reports) / len(reports), 1) if reports else 0.0
    avg_prose = round(sum(r["prose"]["prose_score"] for r in reports) / len(reports), 2) if reports else 0.0
    worst = sorted(reports, key=lambda x: (x["learner_score"], x["words"]))[:15]

    return {
        "total_files": len(reports),
        "avg_learner_score": avg_score,
        "avg_prose_score": avg_prose,
        "tracks": dict(track_counts),
        "depth_distribution": dict(depth_counts),
        "findings_by_priority": dict(priority_counts),
        "findings_by_category": dict(category_counts),
        "top_academic_jargon": jargon_counter.most_common(10),
        "top_priority_files": [
            {
                "path": r["path"],
                "track": r["track"],
                "learner_score": r["learner_score"],
                "words": r["words"],
                "prose_score": r["prose"]["prose_score"],
                "finding_count": len(r["findings"]),
                "top_issues": [f["issue"] for f in r["findings"][:3]],
            }
            for r in worst
        ],
        "wiki": wiki,
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# ReAct Course & Wiki Analysis Report",
        "",
        f"- **Files Analyzed:** `{summary['total_files']}`",
        f"- **Average Learner-Readiness Score:** `{summary['avg_learner_score']}/100`",
        f"- **Average Prose Fluency Score:** `{summary['avg_prose_score']}/5`",
        f"- **Tracks:** `{summary['tracks']}`",
        f"- **Depth Tiers:** `{summary['depth_distribution']}`",
        f"- **Findings by Priority:** `{summary['findings_by_priority']}`",
        f"- **Findings by Category:** `{summary['findings_by_category']}`",
        "",
        "## Wiki Status",
        f"- `docs/wiki-index.js`: `{summary['wiki']['wiki_index_exists']}` | `docs/pages/*.json`: `{summary['wiki']['page_json_count']}` | `docs/pages/*.js`: `{summary['wiki']['page_js_count']}`",
        f"- UX Features: Track Tabs=`{summary['wiki']['has_track_tabs']}`, Progress Bar=`{summary['wiki']['has_progress_bar']}`, Search=`{summary['wiki']['has_search']}`, TOC=`{summary['wiki']['has_toc']}`, Theme Toggle=`{summary['wiki']['has_theme_toggle']}`",
        "",
    ]
    if summary["top_academic_jargon"]:
        lines.append("## Most Frequent Heavy Academic Jargon")
        for term, cnt in summary["top_academic_jargon"]:
            lines.append(f"- `{term}`: {cnt} file(s)")
        lines.append("")

    lines.append("## Top Priority Files for Enhancement")
    lines.append("| File | Track | Score | Prose | Words | Top Issues |")
    lines.append("| :--- | :--- | :---: | :---: | :---: | :--- |")
    for item in summary["top_priority_files"]:
        issues = "; ".join(item["top_issues"]) if item["top_issues"] else "None"
        lines.append(
            f"| `{item['path']}` | {item['track'].upper()} | {item['learner_score']} | {item['prose_score']}/5 | {item['words']} | {issues} |"
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze curriculum syllabus, prose, jargon, depth, and wiki readiness.")
    parser.add_argument("--track", choices=["all", "dsa", "lld", "hld"], default="all")
    parser.add_argument("--path", default=None, help="Optional single file or directory.")
    parser.add_argument("--json", action="store_true", help="Emit full JSON output.")
    parser.add_argument("--include-files", action="store_true", help="Include per-file reports in JSON output.")
    parser.add_argument("--limit", type=int, default=0, help="Optional max files to return in worst-first order.")
    args = parser.parse_args()

    files = collect_files(args.track, args.path)
    reports = [analyze_file(f) for f in files]
    wiki = analyze_wiki()
    summary = build_summary(reports, wiki)

    if args.json:
        payload: dict[str, Any] = {"summary": summary}
        if args.include_files:
            ordered = sorted(reports, key=lambda r: (r["learner_score"], r["words"]))
            if args.limit > 0:
                ordered = ordered[: args.limit]
            payload["files"] = ordered
        print(json.dumps(payload, indent=2))
    else:
        print(render_markdown(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
