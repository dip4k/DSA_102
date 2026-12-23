"""Unit tests verifying the static Study Wiki bundle in docs/."""

import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"
PAGES_DIR = DOCS_DIR / "pages"
ASSETS_SRC = REPO_ROOT / "assets"
ASSETS_DEST = DOCS_DIR / "assets"


class TestWikiBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        index_js = DOCS_DIR / "wiki-index.js"
        assert index_js.exists(), "docs/wiki-index.js is missing. Run scripts/build_wiki_data.py first."
        raw = index_js.read_text(encoding="utf-8")
        prefix = "window.WIKI_INDEX = "
        assert raw.startswith(prefix), "wiki-index.js must assign window.WIKI_INDEX"
        json_text = raw[len(prefix) :].rstrip(";\n ")
        cls.index = json.loads(json_text)

    def test_core_ui_files_exist(self) -> None:
        for filename in ("index.html", "styles.css", "app.js", "wiki-index.js", "README.md"):
            self.assertTrue((DOCS_DIR / filename).is_file(), f"Missing docs/{filename}")

    def test_required_sidebar_sections_present(self) -> None:
        track_ids = {t["id"] for t in self.index.get("tracks", [])}
        self.assertEqual({"dsa", "lld", "system-design"}, track_ids)

        group_ids = {g["id"] for g in self.index["groups"]}
        expected = {
            "start-here",
            "weeks",
            "paradigms",
            "lld-overview",
            "sys-overview",
            "practice-solutions",
            "learning-tracking",
        }
        self.assertEqual(expected, expected & group_ids)

    def test_all_19_weeks_grouped(self) -> None:
        weeks_group = next(g for g in self.index["groups"] if g["id"] == "weeks")
        self.assertEqual(len(weeks_group["subgroups"]), 19)

    def test_all_pages_bundled_with_valid_payloads(self) -> None:
        pages = self.index["pages"]
        self.assertGreater(len(pages), 300)

        # Ensure zero duplicate page IDs across all sidebar groups/subgroups
        seen_nav_ids: list[str] = []
        for g in self.index["groups"]:
            seen_nav_ids.extend(g["items"])
            for sg in g["subgroups"]:
                seen_nav_ids.extend(sg["items"])
        self.assertEqual(len(seen_nav_ids), len(set(seen_nav_ids)), "Duplicate page IDs found in sidebar navigation")

        for pid, meta in pages.items():
            json_file = PAGES_DIR / f"{pid}.json"
            js_file = PAGES_DIR / f"{pid}.js"
            self.assertTrue(json_file.is_file(), f"Missing page JSON: {json_file}")
            self.assertTrue(js_file.is_file(), f"Missing page JS fallback: {js_file}")

            payload = json.loads(json_file.read_text(encoding="utf-8"))
            self.assertEqual(payload["id"], pid)
            self.assertTrue(payload["title"])
            if payload["prevId"]:
                self.assertIn(payload["prevId"], pages)
            if payload["nextId"]:
                self.assertIn(payload["nextId"], pages)

    def test_senior_solutions_bundled_without_notebooks(self) -> None:
        senior_dir = REPO_ROOT / "Senior_problem_solution"
        expected_guides = sorted(p.relative_to(REPO_ROOT).as_posix() for p in senior_dir.glob("*.md"))
        self.assertGreater(len(expected_guides), 20)

        for guide_path in expected_guides:
            self.assertIn(guide_path, self.index["pathToId"])

        for meta in self.index["pages"].values():
            self.assertNotEqual(meta["type"], "ipynb", "Incomplete .ipynb notebooks should be excluded")

    def test_all_assets_copied(self) -> None:
        if not ASSETS_SRC.exists():
            return
        for src_file in ASSETS_SRC.iterdir():
            if src_file.is_file():
                dest_file = ASSETS_DEST / src_file.name
                self.assertTrue(dest_file.is_file(), f"Missing copied asset: {dest_file}")


if __name__ == "__main__":
    unittest.main()
