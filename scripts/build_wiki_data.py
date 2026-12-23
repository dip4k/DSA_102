#!/usr/bin/env python3
"""
Static Wiki Bundler for DSA_Master_Curriculum_v8.

Reads Markdown (.md), Jupyter Notebooks (.ipynb), and assets/ from the repo root
without modifying any source files, and outputs:
  - docs/assets/*           (copied PNG/image assets)
  - docs/wiki-index.js      (lightweight navigation tree, path map, and search index)
  - docs/pages/<id>.json    (per-page JSON payload for HTTP lazy-loading)
  - docs/pages/<id>.js      (JSONP-style fallback for local file:// viewing)
"""

from __future__ import annotations

import hashlib
import json
import os
import posixpath
import re
import shutil
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"
PAGES_DIR = DOCS_DIR / "pages"
ASSETS_SRC = REPO_ROOT / "assets"
ASSETS_DEST = DOCS_DIR / "assets"

# Folders excluded from indexing (archived, internal authoring, or boilerplate support files)
EXCLUDED_DIRS = {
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
}

# Root/meta files excluded from the learner-facing wiki
EXCLUDED_FILES = {
    "GEMINI.md",
    "COMPLETE_CONTENT_INDEX.md",
    "practice list.md",
}


def make_page_id(rel_posix: str) -> str:
    """Create a deterministic, URL-safe page ID from a relative POSIX path."""
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", rel_posix.lower()).strip("-")
    if len(slug) > 80:
        digest = hashlib.sha1(rel_posix.encode("utf-8")).hexdigest()[:8]
        slug = f"{slug[:71]}-{digest}"
    return slug


def extract_title(rel_posix: str, content: str, file_type: str) -> str:
    """Extract a human-friendly title from the first H1 heading or filename."""
    if file_type == "ipynb":
        try:
            nb = json.loads(content)
            for cell in nb.get("cells", []):
                if cell.get("cell_type") == "markdown":
                    src = "".join(cell.get("source", []))
                    for line in src.splitlines():
                        m = re.match(r"^\s*#\s+(.+)$", line)
                        if m:
                            return clean_title(m.group(1))
        except Exception:
            pass
    else:
        in_fence = False
        for line in content.splitlines():
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            m = re.match(r"^\s*#\s+(.+)$", line)
            if m:
                return clean_title(m.group(1))

    stem = Path(rel_posix).stem
    if stem.lower() == "readme":
        parent = Path(rel_posix).parent.name
        return format_folder_label(parent) if parent else "Overview"
    return stem.replace("_", " ")


def clean_title(raw: str) -> str:
    """Strip markdown formatting from a heading title."""
    t = re.sub(r"`([^`]+)`", r"\1", raw)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    t = re.sub(r"[*_~]+", "", t)
    return t.strip()


_ACRONYMS = {
    "DSA", "LLD", "HLD", "OOD", "DDD", "OOP", "SOLID", "API", "URL", "ID", "ROI",
    "FAANG", "RAM", "DP", "BFS", "DFS", "BST", "DSU", "FFT", "LRU", "TTL", "SQL",
    "NOSQL", "CDC", "DI", "IO", "II", "III", "IV", "VI", "VII", "VIII", "IX", "X",
    "AI", "UI", "DB", "CS", "PR", "QA", "TTL", "CQRS", "2PC",
}


def smart_title_case(text: str) -> str:
    """Normalize ALL-CAPS or inconsistent casing into clean Title Case while preserving acronyms."""
    # Only normalize words that are ALL CAPS (>2 chars and not a known acronym) or lowercase
    small_words = {"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to", "vs", "with"}
    words = text.split()
    out = []
    for i, w in enumerate(words):
        bare = re.sub(r"^[^A-Za-z0-9]+|[^A-Za-z0-9]+$", "", w)
        upper = bare.upper()
        if upper in _ACRONYMS:
            # Preserve exact acronym casing (e.g. NoSQL)
            fixed = "NoSQL" if upper == "NOSQL" else upper
            out.append(w.replace(bare, fixed) if bare else w)
        elif bare.isupper() and len(bare) > 2:
            c = bare.capitalize()
            if i > 0 and c.lower() in small_words:
                c = c.lower()
            out.append(w.replace(bare, c))
        elif i > 0 and bare.lower() in small_words and not bare[0:1].isupper():
            out.append(w.lower())
        else:
            out.append(w)
    return " ".join(out)


def format_sidebar_title(rel_posix: str, raw_title: str) -> str:
    """Produce a concise, emoji-free, consistently cased label for the sidebar tree."""
    # Strip leading emojis and decorative symbols
    t = re.sub(r"^[\W_]+", lambda m: "" if any(ord(ch) > 127 for ch in m.group(0)) else m.group(0), raw_title).strip()
    t = re.sub(r"[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f]+", "", t).strip()

    name_lower = Path(rel_posix).name.lower()

    # Special clean names for templates & overviews
    if name_lower == "_template.md":
        return "🟢 Greenfield Worksheet Template"
    if name_lower == "_brownfield_template.md":
        return "🟠 Brownfield Worksheet Template"
    if rel_posix == "START_HERE.md":
        return "Start Here"
    if rel_posix == "Readme.md":
        return "Curriculum Overview"
    if rel_posix == "COMPLETE_SYLLABUS.md":
        return "Complete Syllabus"
    if rel_posix == "Senior_dsa_question_list.md":
        return "Senior DSA Question List"
    if rel_posix == "Senior_problem_solution/README.md":
        return "Overview & Master Index"
    if rel_posix == "LLD/README.md":
        return "LLD Master Curriculum"
    if rel_posix == "system-design/README.md":
        return "System Design Hub"
    if rel_posix == "learning_tracking/README.md":
        return "Tracking Overview"
    if rel_posix == "Paradigms/README.md":
        return "Paradigms Overview"
    if re.match(r"^week_\d+_.+/readme\.md$", rel_posix, re.I):
        return "📖 Week Overview"

    # Strip redundant prefixes/suffixes
    t = re.sub(r"^Brownfield Enhancement Practice Worksheet:\s*", "", t, flags=re.I)
    t = re.sub(r"^System Design Practice Worksheet:\s*", "", t, flags=re.I)
    t = re.sub(r"^System Design:\s*", "", t, flags=re.I)
    t = re.sub(r"^TRACK\s*\d+:\s*", "", t, flags=re.I)
    t = re.sub(r"^Week\s*0?(\d+)\s+Day\s*0?(\d+)(?:\s*Part\s*([AB]))?\s*[:\-–—]\s*", lambda m: f"Day {int(m.group(2)):02d}{(' ' + m.group(3)) if m.group(3) else ''}: ", t, flags=re.I)
    t = re.sub(r"\s*[—–-]\s*(Complete\s+)?Engineering Guide\s*$", "", t, flags=re.I)
    t = re.sub(r"\s*\(Family\s*\d+:\s*([^)]+)\)\s*$", "", t, flags=re.I)
    t = re.sub(r"^Phase\s*0?(\d+)\s*:\s*", lambda m: f"{int(m.group(1)):02d}. ", t, flags=re.I)

    # Normalize ALL-CAPS segments
    t = smart_title_case(t).strip(" :-–—")

    # Add consistent numbering from filename prefix if not already numbered
    file_num_m = re.match(r"^(\d+)_", Path(rel_posix).name)
    if file_num_m and not re.match(r"^\d+[\.\):]", t):
        num = int(file_num_m.group(1))
        t = f"{num:02d}. {t}"

    # Add semantic icons for System Design Greenfield vs Brownfield & Week extras
    if rel_posix.startswith("system-design/problems/06_brownfield_enhancements/"):
        t = f"🟠 {t}"
    elif rel_posix.startswith("system-design/problems/"):
        t = f"🟢 {t}"
    elif rel_posix.startswith("system-design/") and "brownfield" in rel_posix.lower():
        t = f"🟠 {t}"
    elif "extended_python" in name_lower:
        t = f"🐍 {t}"
    elif "extended_csharp" in name_lower:
        t = f"🔷 {t}"
    elif "full_playbook" in name_lower:
        t = f"📘 {t}"
    elif "visual" in name_lower and "playbook" in name_lower:
        t = f"🎨 {t}"

    return t or raw_title


def format_folder_label(name: str) -> str:
    """Format a week or topic folder name into a readable sidebar label."""
    m = re.match(r"^week_(\d+)_(.+)$", name, re.I)
    if m:
        num = m.group(1)
        rest = m.group(2).replace("_", " ").title()
        rest = re.sub(r"\bIi\b", "II", rest)
        rest = re.sub(r"\bIii\b", "III", rest)
        rest = re.sub(r"\bDp\b", "DP", rest)
        rest = re.sub(r"\bDs\b", "DS", rest)
        rest = re.sub(r"\bHld\b", "HLD", rest)
        rest = re.sub(r"\bFft\b", "FFT", rest)
        return f"Week {num}: {rest}"
    return name.replace("_", " ").replace("-", " ").title()


def extract_headings(content: str, file_type: str) -> list[dict[str, Any]]:
    """Extract H2-H3 headings for 'On This Page' TOC."""
    headings: list[dict[str, Any]] = []
    if file_type == "ipynb":
        try:
            nb = json.loads(content)
            md_lines: list[str] = []
            for cell in nb.get("cells", []):
                if cell.get("cell_type") == "markdown":
                    md_lines.extend("".join(cell.get("source", [])).splitlines())
            lines = md_lines
        except Exception:
            lines = []
    else:
        lines = content.splitlines()

    in_fence = False
    seen_slugs: dict[str, int] = {}
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^(#{1,3})\s+(.+)$", stripped)
        if m:
            level = len(m.group(1))
            text = clean_title(m.group(2))
            if not text:
                continue
            base_slug = re.sub(r"[^\w\s-]", "", text.lower()).strip()
            base_slug = re.sub(r"[\s_]+", "-", base_slug) or "section"
            count = seen_slugs.get(base_slug, 0)
            seen_slugs[base_slug] = count + 1
            slug = f"{base_slug}-{count}" if count > 0 else base_slug
            headings.append({"level": level, "text": text, "id": slug})
    return headings


def rewrite_asset_links(text: str, rel_posix: str, asset_names: set[str]) -> str:
    """Rewrite relative image links pointing to assets/ so they resolve to docs/assets/<file>."""
    page_dir = posixpath.dirname(rel_posix)

    def _resolve_img(url: str) -> str:
        if re.match(r"^(https?:|data:|#|/)", url.strip(), re.I):
            return url
        clean_url = url.strip().split("?")[0].split("#")[0]
        joined = posixpath.normpath(posixpath.join(page_dir, clean_url)) if page_dir else posixpath.normpath(clean_url)
        basename = posixpath.basename(joined)
        if (joined.startswith("assets/") or "/assets/" in joined) and basename in asset_names:
            return f"assets/{basename}"
        if basename in asset_names:
            return f"assets/{basename}"
        return url

    text = re.sub(
        r"(!\[[^\]]*\]\()([^)\s]+)(\s*(?:\"[^\"]*\")?\))",
        lambda m: f"{m.group(1)}{_resolve_img(m.group(2))}{m.group(3)}",
        text,
    )
    text = re.sub(
        r'(<img\b[^>]*?\bsrc=["\'])([^"\']+)(["\'])',
        lambda m: f"{m.group(1)}{_resolve_img(m.group(2))}{m.group(3)}",
        text,
        flags=re.IGNORECASE,
    )
    return text


def build_search_text(content: str, file_type: str, max_chars: int = 2400) -> str:
    """Create a condensed plain-text string for fast client-side full-text search."""
    if file_type == "ipynb":
        try:
            nb = json.loads(content)
            parts = []
            for cell in nb.get("cells", []):
                parts.append("".join(cell.get("source", [])))
            raw = "\n".join(parts)
        except Exception:
            raw = content
    else:
        raw = content

    # Strip code fences' noise markers, markdown punctuation, HTML tags
    raw = re.sub(r"```[\w+-]*", " ", raw)
    raw = re.sub(r"<[^>]+>", " ", raw)
    raw = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", raw)
    raw = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", raw)
    raw = re.sub(r"[#*_`>|~-]+", " ", raw)
    raw = re.sub(r"\s+", " ", raw).strip()
    return raw[:max_chars]


def week_file_sort_key(rel_posix: str) -> tuple[int, str]:
    """Sort files inside a week folder: README -> Day 01..06 -> Extended -> Full Playbook -> Visual Playbook -> other."""
    name = Path(rel_posix).name.lower()
    if name == "readme.md":
        return (0, name)
    day_m = re.search(r"day_?(\d+)", name)
    if day_m:
        return (10 + int(day_m.group(1)), name)
    if "extended_python" in name:
        return (30, name)
    if "extended_csharp" in name:
        return (31, name)
    if "full_playbook" in name:
        return (40, name)
    if "visual" in name and "playbook" in name:
        return (41, name)
    return (50, name)


def collect_files() -> list[dict[str, Any]]:
    """Collect and categorize all .md and .ipynb files into structured sidebar groups."""
    all_files: dict[str, Path] = {}
    for p in REPO_ROOT.rglob("*.md"):
        rel = p.relative_to(REPO_ROOT)
        if any(part in EXCLUDED_DIRS for part in rel.parts):
            continue
        if rel.as_posix() in EXCLUDED_FILES:
            continue
        all_files[rel.as_posix()] = p

    groups: list[dict[str, Any]] = []
    assigned: set[str] = set()

    def take(rel_posix: str) -> str | None:
        if rel_posix in all_files and rel_posix not in assigned:
            assigned.add(rel_posix)
            return rel_posix
        return None

    # 1. Start Here & Syllabi (High-ROI entrypoints only)
    start_order = [
        "START_HERE.md",
        "Readme.md",
        "COMPLETE_SYLLABUS.md",
        "Top_10_Company_High_ROI_DSA_Curriculum.md",
        "Top_20_Company_High_ROI_DSA_Curriculum.md",
        "Senior_dsa_question_list.md",
    ]
    start_items = [p for p in (take(x) for x in start_order) if p]

    groups.append({
        "id": "start-here",
        "title": "Start Here & Syllabi",
        "icon": "🧭",
        "defaultOpen": True,
        "items": [p for p in start_items if p],
        "subgroups": [],
    })

    # 2. Weeks 01-19
    week_dirs = sorted(
        {
            rel_posix.split("/")[0]
            for rel_posix in all_files
            if re.match(r"^week_\d+_", rel_posix.split("/")[0], re.I)
        }
    )
    week_subgroups = []
    for wdir in week_dirs:
        wfiles = [
            rp for rp in all_files
            if rp.startswith(f"{wdir}/") and rp not in assigned
        ]
        wfiles.sort(key=week_file_sort_key)
        for rp in wfiles:
            assigned.add(rp)
        if wfiles:
            week_subgroups.append({
                "id": make_page_id(wdir),
                "title": format_folder_label(wdir),
                "items": wfiles,
            })

    groups.append({
        "id": "weeks",
        "title": "Weeks 01–19 Curriculum",
        "icon": "📅",
        "defaultOpen": True,
        "items": [],
        "subgroups": week_subgroups,
    })

    # 3. Paradigms & Complexity
    paradigm_files = sorted(
        [rp for rp in all_files if rp.startswith("Paradigms/") and rp not in assigned],
        key=lambda x: (0 if x.lower().endswith("readme.md") else 1, x.lower()),
    )
    for rp in paradigm_files:
        assigned.add(rp)
    groups.append({
        "id": "paradigms",
        "title": "Paradigms & Complexity",
        "icon": "🧠",
        "defaultOpen": False,
        "items": paradigm_files,
        "subgroups": [],
    })

    # 4. LLD Track Groups
    lld_overview = sorted(
        [rp for rp in all_files if rp in ("LLD/README.md", "LLD/Master_80_20_Roadmap.md") and rp not in assigned],
        key=lambda x: (0 if x.endswith("README.md") else 1, x),
    )
    lld_concepts = sorted([rp for rp in all_files if rp.startswith("LLD/00_Core_Concepts/") and rp not in assigned])
    lld_plans = sorted([rp for rp in all_files if rp.startswith("LLD/00_Study_Plans/") and rp not in assigned])
    lld_t1 = sorted([rp for rp in all_files if rp.startswith("LLD/01_Tier1_Highest_Priority/") and rp not in assigned])
    lld_t2 = sorted([rp for rp in all_files if rp.startswith("LLD/02_Tier2_Classic_LLD/") and rp not in assigned])
    lld_t3 = sorted([rp for rp in all_files if rp.startswith("LLD/03_Tier3_DSA_Screening/") and rp not in assigned])
    lld_t4 = sorted([rp for rp in all_files if rp.startswith("LLD/04_Tier4_Senior_Backend/") and rp not in assigned])
    lld_other = sorted([rp for rp in all_files if rp.startswith("LLD/") and rp not in assigned and rp not in (lld_overview + lld_concepts + lld_plans + lld_t1 + lld_t2 + lld_t3 + lld_t4)])
    for rp in lld_overview + lld_concepts + lld_plans + lld_t1 + lld_t2 + lld_t3 + lld_t4 + lld_other:
        assigned.add(rp)

    lld_groups = [
        {"id": "lld-overview", "title": "Overview & 80/20 Roadmap", "icon": "🗺️", "defaultOpen": True, "items": lld_overview, "subgroups": [], "track": "lld"},
        {"id": "lld-core-concepts", "title": "Core OOD & SOLID Concepts", "icon": "🧱", "defaultOpen": True, "items": lld_concepts, "subgroups": [], "track": "lld"},
        {"id": "lld-study-plans", "title": "Study Plans", "icon": "📅", "defaultOpen": False, "items": lld_plans, "subgroups": [], "track": "lld"},
        {"id": "lld-tier1", "title": "Tier 1: Highest Priority", "icon": "⭐", "defaultOpen": True, "items": lld_t1, "subgroups": [], "track": "lld"},
        {"id": "lld-tier2", "title": "Tier 2: Classic LLD", "icon": "🏛️", "defaultOpen": False, "items": lld_t2, "subgroups": [], "track": "lld"},
        {"id": "lld-tier3", "title": "Tier 3: DSA Screening", "icon": "⚡", "defaultOpen": False, "items": lld_t3, "subgroups": [], "track": "lld"},
        {"id": "lld-tier4", "title": "Tier 4: Senior Backend", "icon": "⚙️", "defaultOpen": False, "items": lld_t4, "subgroups": [], "track": "lld"},
    ]
    if lld_other:
        lld_groups.append({"id": "lld-archive", "title": "Archive & Extras", "icon": "📦", "defaultOpen": False, "items": lld_other, "subgroups": [], "track": "lld"})
    groups.extend([g for g in lld_groups if g["items"]])

    # 5. System Design Track Groups (with nested category tree + Greenfield/Brownfield icons)
    sys_overview = sorted(
        [rp for rp in all_files if rp in (
            "system-design/README.md",
            "system-design/FAANG_HLD_Syllabus.md",
            "system-design/hld_v2.md",
            "system-design/Scalable System Design.md",
        ) and rp not in assigned],
        key=lambda x: (0 if x.endswith("README.md") else 1, x),
    )

    sys_prob_dirs = sorted({
        rp.split("/")[2]
        for rp in all_files
        if rp.startswith("system-design/problems/") and len(rp.split("/")) == 4 and rp not in assigned
    })
    sys_prob_subgroups = []
    for sdir in sys_prob_dirs:
        sfiles = sorted([
            rp for rp in all_files
            if rp.startswith(f"system-design/problems/{sdir}/") and rp not in assigned
        ])
        if not sfiles:
            continue
        is_brown = "brownfield" in sdir.lower()
        icon = "🟠" if is_brown else "🟢"
        cat_m = re.match(r"^(\d+)_(.+)$", sdir)
        cat_label = f"{icon} {int(cat_m.group(1)):02d}. {smart_title_case(cat_m.group(2).replace('_', ' ').title())}" if cat_m else f"{icon} {sdir}"
        sys_prob_subgroups.append({
            "id": make_page_id(f"sys-{sdir}"),
            "title": cat_label,
            "items": sfiles,
        })
        for rp in sfiles:
            assigned.add(rp)

    sys_templates = sorted([
        rp for rp in all_files
        if rp.startswith("system-design/problems/") and rp not in assigned
    ])
    if sys_templates:
        sys_prob_subgroups.append({
            "id": "sys-templates",
            "title": "📋 Practice Templates",
            "items": sys_templates,
        })
        for rp in sys_templates:
            assigned.add(rp)

    sys_frameworks = sorted([
        rp for rp in all_files
        if rp.startswith("system-design/") and rp not in assigned and rp not in sys_overview
    ])
    for rp in sys_overview + sys_frameworks:
        assigned.add(rp)

    sys_groups = [
        {"id": "sys-overview", "title": "Overview & HLD Syllabi", "icon": "🌐", "defaultOpen": True, "items": sys_overview, "subgroups": [], "track": "system-design"},
        {"id": "sys-frameworks", "title": "Core Frameworks & Playbooks", "icon": "📐", "defaultOpen": True, "items": sys_frameworks, "subgroups": [], "track": "system-design"},
        {"id": "sys-problems", "title": "System Design Problems", "icon": "🏗️", "defaultOpen": True, "items": [], "subgroups": sys_prob_subgroups, "track": "system-design"},
    ]
    groups.extend([g for g in sys_groups if g["items"] or g["subgroups"]])

    # 5. Senior Solutions & Interview Prep (deduplicated)
    senior_sols = sorted(
        [rp for rp in all_files if rp.startswith("Senior_problem_solution/") and rp not in assigned],
        key=lambda x: (0 if x.lower().endswith("readme.md") else 1, x.lower()),
    )
    for rp in senior_sols:
        assigned.add(rp)

    coding_practice = sorted(
        [rp for rp in all_files if rp.startswith("Coding_Practice/") and rp not in assigned]
    )
    for rp in coding_practice:
        assigned.add(rp)

    traversal_guides = sorted(
        [rp for rp in all_files if rp.startswith("traversal guides/") and rp not in assigned]
    )
    for rp in traversal_guides:
        assigned.add(rp)

    practice_subgroups = []
    if senior_sols:
        practice_subgroups.append({"id": "senior-solutions", "title": "Senior Problem Solutions (25 Phases)", "items": senior_sols})
    if coding_practice:
        practice_subgroups.append({"id": "coding-practice-lists", "title": "Interview Prep & Problem Lists", "items": coding_practice})
    if traversal_guides:
        practice_subgroups.append({"id": "traversal-guides", "title": "Pattern Traversal Guides", "items": traversal_guides})

    groups.append({
        "id": "practice-solutions",
        "title": "Senior Solutions & Interview Prep",
        "icon": "💻",
        "defaultOpen": False,
        "items": [],
        "subgroups": practice_subgroups,
    })

    # 6. Learning Tracking
    tracking_files = sorted(
        [rp for rp in all_files if rp.startswith("learning_tracking/") and rp not in assigned],
        key=lambda x: (0 if x.lower().endswith("readme.md") else 1, x.lower()),
    )
    for rp in tracking_files:
        assigned.add(rp)

    groups.append({
        "id": "learning-tracking",
        "title": "Learning Tracking",
        "icon": "📈",
        "defaultOpen": False,
        "items": tracking_files,
        "subgroups": [],
    })

    return groups, all_files  # type: ignore[return-value]


def copy_assets() -> set[str]:
    """Copy assets/ into docs/assets/ and return the set of copied filenames."""
    ASSETS_DEST.mkdir(parents=True, exist_ok=True)
    asset_names: set[str] = set()
    if ASSETS_SRC.exists():
        for item in ASSETS_SRC.iterdir():
            if item.is_file():
                shutil.copy2(item, ASSETS_DEST / item.name)
                asset_names.add(item.name)
    return asset_names


def build_virtual_pages(
    path_to_id: dict[str, str],
    week_subgroups: list[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Create concise, practice-focused Home and Weeks Overview virtual pages."""
    home_md = """# 🎯 Practice & Interview-Ready Hub

Welcome to your **Senior Engineering Interview Prep Wiki**. Everything here is organized into **3 focused tracks** so you can jump straight to what moves the needle in 45-minute technical interviews.

---

## 🧭 Choose Your Track

| Track | What It Covers | How It Helps You Pass | Start Here |
| :--- | :--- | :--- | :--- |
| **DSA** | 19-week pattern curriculum, Paradigms, 25-Phase Senior Solutions (C# & Python) | Builds invariant-first problem recognition without memorizing 500 random problems | [Start Here & Syllabi](START_HERE.md) · [Senior 25-Phase Solutions](Senior_problem_solution/README.md) |
| **LLD** | 6-Phase OOD Arc, SOLID, GoF patterns, thread-safe C# & Python implementations | Prepares you for live coding + concurrency + extensibility curveballs | [LLD Master Curriculum](LLD/README.md) |
| **System Design** | 5-Phase Delivery Framework, DB & scaling playbooks, Greenfield & Brownfield cases | Gives you a repeatable 45-minute structure for architecture & trade-off defense | [System Design Hub](system-design/README.md) |

---

## ⚡ 4-Step Interview-Ready Practice Loop

1. **Pick a High-ROI Pattern or Topic** — Use [Top 10 High-ROI DSA](Top_10_Company_High_ROI_DSA_Curriculum.md) or [Senior 25-Phase Solutions](Senior_problem_solution/README.md) instead of reading everything linearly.
2. **Lock In the Mental Model** — Read the *Intuitive Hook*, *Invariant*, and *Visual Trace* before looking at code.
3. **Implement & Dry-Run Edge Cases** — Write C# or Python first, then verify empty, single-element, duplicate, and boundary cases.
4. **Track & Review** — Mark pages as **Read ✓** in the top bar and log weak spots in [Learning Tracking](learning_tracking/README.md).

---

## 📚 Core DSA Section Guides

| Section | Purpose | Core Entrypoint |
| :--- | :--- | :--- |
| **Start Here & Syllabi** | Study tracks, ROI roadmaps, and full syllabus | [START_HERE.md](START_HERE.md) |
| **Weeks 01–19 Curriculum** | Step-by-step weekly fundamentals, patterns, and playbooks | [Week 01: Foundations](week_01_foundations_i_computational_fundamentals/README.md) |
| **Paradigms & Complexity** | Greedy vs. DP, Divide & Conquer, Backtracking, Amortized Analysis | [Paradigms Guide](Paradigms/README.md) |
| **Senior Solutions & Interview Prep** | 164 Senior problems across 25 phases + Blind/Hybrid lists | [Senior Solutions Index](Senior_problem_solution/README.md) |
| **Learning Tracking** | Practice logs, question bank, and mock interview logs | [Learning Tracking](learning_tracking/README.md) |
"""

    weeks_lines = [
        "# 📅 Weeks 01–19 Curriculum Overview",
        "",
        "> **How to use this section:** Each week focuses on one core theme with `Day 01–06` instructional guides, C# & Python deep dives, and visual playbooks. If you are on an accelerated timeline, prioritize **Weeks 04–13** and **Weeks 19**.",
        "",
        "| Week | Focus Area | Guide |",
        "| :--- | :--- | :--- |",
    ]
    for sg in week_subgroups:
        readme_path = next((p for p in sg["items"] if p.lower().endswith("readme.md")), sg["items"][0])
        weeks_lines.append(f"| **{sg['title'].split(':')[0]}** | {sg['title'].split(':', 1)[-1].strip()} | [{sg['title']}]({readme_path}) |")

    weeks_md = "\n".join(weeks_lines) + "\n"

    return {
        "wiki-home": {
            "id": "wiki-home",
            "path": "HOME.md",
            "title": "🎯 Practice & Interview-Ready Hub",
            "type": "md",
            "track": "dsa",
            "content": home_md,
        },
        "weeks-overview": {
            "id": "weeks-overview",
            "path": "WEEKS_OVERVIEW.md",
            "title": "📅 Weeks 01–19 Curriculum Overview",
            "type": "md",
            "track": "dsa",
            "content": weeks_md,
        },
    }


def build() -> dict[str, Any]:
    """Run the full static wiki build."""
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    if PAGES_DIR.exists():
        shutil.rmtree(PAGES_DIR)
    PAGES_DIR.mkdir(parents=True, exist_ok=True)

    asset_names = copy_assets()
    groups, all_files = collect_files()

    # Flatten ordered list of page paths for Prev/Next navigation and track lookup
    ordered_paths: list[str] = []
    path_to_track: dict[str, str] = {}
    for grp in groups:
        track = grp.get("track", "dsa")
        for p in grp["items"]:
            ordered_paths.append(p)
            path_to_track[p] = track
        for sub in grp["subgroups"]:
            for p in sub["items"]:
                ordered_paths.append(p)
                path_to_track[p] = track

    path_to_id: dict[str, str] = {}
    pages_meta: dict[str, dict[str, Any]] = {}
    search_index: list[dict[str, Any]] = []

    for rp in ordered_paths:
        pid = make_page_id(rp)
        # Guarantee uniqueness
        while pid in pages_meta:
            pid = f"{pid}-dup"
        path_to_id[rp] = pid

    for idx, rp in enumerate(ordered_paths):
        pid = path_to_id[rp]
        src_path = REPO_ROOT / rp
        raw_content = src_path.read_text(encoding="utf-8", errors="replace")
        file_type = "ipynb" if rp.endswith(".ipynb") else "md"
        title = extract_title(rp, raw_content, file_type)
        headings = extract_headings(raw_content, file_type)

        prev_id = path_to_id[ordered_paths[idx - 1]] if idx > 0 else None
        next_id = path_to_id[ordered_paths[idx + 1]] if idx + 1 < len(ordered_paths) else None

        if file_type == "md":
            processed_content: Any = rewrite_asset_links(raw_content, rp, asset_names)
        else:
            try:
                nb_data = json.loads(raw_content)
                for cell in nb_data.get("cells", []):
                    if cell.get("cell_type") == "markdown":
                        src = "".join(cell.get("source", []))
                        cell["source"] = [rewrite_asset_links(src, rp, asset_names)]
                processed_content = nb_data
            except Exception:
                processed_content = {"cells": []}

        page_payload = {
            "id": pid,
            "path": rp,
            "title": title,
            "type": file_type,
            "headings": headings,
            "prevId": prev_id,
            "nextId": next_id,
            "content": processed_content,
        }

        # Write JSON for HTTP fetch
        json_path = PAGES_DIR / f"{pid}.json"
        json_str = json.dumps(page_payload, ensure_ascii=False)
        json_path.write_text(json_str, encoding="utf-8")

        # Write JS wrapper for local file:// fallback
        js_path = PAGES_DIR / f"{pid}.js"
        js_path.write_text(f"window.__WIKI_PAGE_CALLBACK__({json_str});\n", encoding="utf-8")

        nav_title = format_sidebar_title(rp, title)
        pages_meta[pid] = {
            "id": pid,
            "path": rp,
            "title": title,
            "navTitle": nav_title,
            "type": file_type,
            "track": path_to_track.get(rp, "dsa"),
            "prevId": prev_id,
            "nextId": next_id,
        }

        search_index.append({
            "id": pid,
            "title": title,
            "path": rp,
            "type": file_type,
            "headings": [h["text"] for h in headings[:15]],
            "text": build_search_text(raw_content, file_type),
        })

    # Map each main group to its core README / overview page
    group_overviews = {
        "start-here": "wiki-home",
        "weeks": "weeks-overview",
        "paradigms": path_to_id.get("Paradigms/README.md"),
        "practice-solutions": path_to_id.get("Senior_problem_solution/README.md"),
        "learning-tracking": path_to_id.get("learning_tracking/README.md"),
        "lld-overview": path_to_id.get("LLD/README.md"),
        "sys-overview": path_to_id.get("system-design/README.md"),
    }

    # Build virtual Home & Weeks Overview pages
    week_grp = next((g for g in groups if g["id"] == "weeks"), None)
    virtual_pages = build_virtual_pages(path_to_id, week_grp["subgroups"] if week_grp else [])
    for vid, vpage in virtual_pages.items():
        vheadings = extract_headings(vpage["content"], "md")
        vpayload = {
            "id": vid,
            "path": vpage["path"],
            "title": vpage["title"],
            "type": "md",
            "headings": vheadings,
            "prevId": None,
            "nextId": path_to_id.get("START_HERE.md"),
            "content": vpage["content"],
        }
        vjson = json.dumps(vpayload, ensure_ascii=False)
        (PAGES_DIR / f"{vid}.json").write_text(vjson, encoding="utf-8")
        (PAGES_DIR / f"{vid}.js").write_text(f"window.__WIKI_PAGE_CALLBACK__({vjson});\n", encoding="utf-8")
        pages_meta[vid] = {
            "id": vid,
            "path": vpage["path"],
            "title": vpage["title"],
            "navTitle": format_sidebar_title(vpage["path"], vpage["title"]),
            "type": "md",
            "track": vpage["track"],
            "prevId": None,
            "nextId": path_to_id.get("START_HERE.md"),
        }
        search_index.append({
            "id": vid,
            "title": vpage["title"],
            "path": vpage["path"],
            "type": "md",
            "headings": [h["text"] for h in vheadings[:15]],
            "text": build_search_text(vpage["content"], "md"),
        })

    # Convert group item paths to page IDs
    nav_groups = []
    for grp in groups:
        nav_groups.append({
            "id": grp["id"],
            "title": grp["title"],
            "icon": grp["icon"],
            "track": grp.get("track", "dsa"),
            "overviewPageId": group_overviews.get(grp["id"]),
            "defaultOpen": grp["defaultOpen"],
            "items": [path_to_id[p] for p in grp["items"]],
            "subgroups": [
                {
                    "id": sub["id"],
                    "title": sub["title"],
                    "items": [path_to_id[p] for p in sub["items"]],
                }
                for sub in grp["subgroups"]
                if sub["items"]
            ],
        })

    default_page_id = "wiki-home"
    tracks = [
        {
            "id": "dsa",
            "label": "DSA",
            "defaultPageId": "wiki-home",
        },
        {
            "id": "lld",
            "label": "LLD",
            "defaultPageId": path_to_id.get("LLD/README.md") or path_to_id.get("LLD/Master_80_20_Roadmap.md") or default_page_id,
        },
        {
            "id": "system-design",
            "label": "System Design",
            "defaultPageId": path_to_id.get("system-design/README.md") or path_to_id.get("system-design/FAANG_HLD_Syllabus.md") or default_page_id,
        },
    ]

    wiki_index = {
        "defaultPageId": default_page_id,
        "totalPages": len(ordered_paths),
        "tracks": tracks,
        "groups": nav_groups,
        "pages": pages_meta,
        "pathToId": path_to_id,
        "searchIndex": search_index,
        "assets": sorted(asset_names),
    }

    index_js_path = DOCS_DIR / "wiki-index.js"
    index_js_path.write_text(
        f"window.WIKI_INDEX = {json.dumps(wiki_index, ensure_ascii=False)};\n",
        encoding="utf-8",
    )

    return {
        "totalPages": len(ordered_paths),
        "assetsCopied": len(asset_names),
        "indexSizeKB": round(index_js_path.stat().st_size / 1024, 1),
    }


if __name__ == "__main__":
    stats = build()
    print(
        f"Built wiki index: {stats['totalPages']} pages, "
        f"{stats['assetsCopied']} assets, "
        f"wiki-index.js = {stats['indexSizeKB']} KB"
    )
