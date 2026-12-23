# DSA Master Curriculum — Study Wiki & Interactive Notebook Runner

This directory contains the static, zero-dependency Study Wiki and WebAssembly Python 3.12 (Pyodide) notebook runner generated from the repository's Markdown, Jupyter Notebooks, and image assets.

## Live Site (GitHub Pages)

- **URL:** https://dip4k.github.io/DSA_102/

## Run Locally

Start a local static HTTP server from the repository root:

```bash
python -m http.server 8000 --directory docs
```

Then open http://localhost:8000 in your browser.

> **Note:** Opening `docs/index.html` directly via `file://` is also supported via automatic `.js` page-loader fallbacks, though HTTP serving is recommended for full Pyodide WebAssembly notebook execution.

## Rebuild Wiki Data

All source `.md`, `.ipynb`, and `assets/` files in the repository root remain the single source of truth. To regenerate `docs/wiki-index.js`, `docs/pages/`, and `docs/assets/`:

```bash
python scripts/build_wiki_data.py
```

## GitHub Pages Deployment

The workflow in `.github/workflows/pages.yml` automatically runs `python scripts/build_wiki_data.py`, executes `tests/test_wiki_bundle.py`, and deploys `docs/` on every push to `main`.
To enable it in your GitHub repository: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
