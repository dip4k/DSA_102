/* ==========================================================================
   DSA Master Curriculum Wiki — Interactive Client App & Pyodide Runner
   ========================================================================== */

(() => {
  "use strict";

  const INDEX = window.WIKI_INDEX || {
    defaultPageId: "",
    totalPages: 0,
    groups: [],
    pages: {},
    pathToId: {},
    searchIndex: [],
    assets: [],
  };

  const ASSET_VERSION = "20270101d";
  const STORAGE_READ_KEY = "dsa-wiki-read-pages";
  const STORAGE_THEME_KEY = "dsa-wiki-color-scheme";
  const PYODIDE_CDN = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js";
  const openSidebarGroups = new Set();

  // DOM Elements
  const appShell = document.getElementById("app-shell");
  const sidebarToggle = document.getElementById("sidebar-toggle");
  const sidebar = document.getElementById("sidebar");
  const sidebarBackdrop = document.getElementById("sidebar-backdrop");
  const sidebarNav = document.getElementById("sidebar-nav");
  const trackTabsEl = document.getElementById("track-tabs");
  const progressCount = document.getElementById("progress-count");
  const progressFill = document.getElementById("progress-fill");
  const progressTrack = document.getElementById("progress-bar-track");

  const articleContainer = document.getElementById("article-container");
  const mainContent = document.getElementById("main-content");
  const topbarBreadcrumb = document.getElementById("topbar-breadcrumb");
  const tocNav = document.getElementById("toc-nav");
  const tocRail = document.getElementById("toc-rail");
  const tocToggleBtn = document.getElementById("toc-toggle");
  const sidebarCollapseBtn = document.getElementById("sidebar-collapse-btn");
  const sidebarExpandBtn = document.getElementById("sidebar-expand-btn");
  const tocCollapseBtn = document.getElementById("toc-collapse-btn");
  const tocExpandBtn = document.getElementById("toc-expand-btn");

  const markReadBtn = document.getElementById("mark-read-btn");
  const themeToggleBtn = document.getElementById("theme-toggle");
  const themeIcon = document.getElementById("theme-icon");

  const pagerPrev = document.getElementById("pager-prev");
  const pagerPrevTitle = document.getElementById("pager-prev-title");
  const pagerNext = document.getElementById("pager-next");
  const pagerNextTitle = document.getElementById("pager-next-title");
  const pagerTop = document.getElementById("pager-top");
  const floatingTopBtn = document.getElementById("floating-top-btn");

  const searchTrigger = document.getElementById("search-trigger");
  const searchDialog = document.getElementById("search-dialog");
  const searchInput = document.getElementById("search-input");
  const searchMeta = document.getElementById("search-meta");
  const searchResultsEl = document.getElementById("search-results");
  const searchCloseBtn = document.getElementById("search-close-btn");

  const mermaidDialog = document.getElementById("mermaid-dialog");
  const mermaidModalCanvas = document.getElementById("mermaid-modal-canvas");
  const mermaidModalClose = document.getElementById("mermaid-modal-close");
  const mermaidModalZoomIn = document.getElementById("mermaid-modal-zoom-in");
  const mermaidModalZoomOut = document.getElementById("mermaid-modal-zoom-out");
  const mermaidModalZoomReset = document.getElementById("mermaid-modal-zoom-reset");
  const mermaidModalZoomLabel = document.getElementById("mermaid-modal-zoom-label");

  // State
  let currentTrack = "dsa";
  let currentPageId = null;
  let currentPageData = null;
  let readPages = loadReadPages();
  let pageCache = new Map();
  let pyodideInstance = null;
  let pyodideLoadingPromise = null;
  let searchMatches = [];
  let searchSelectedIndex = 0;
  let modalZoom = 1;
  let tocHeadings = [];
  let mermaidRenderGen = 0;
  let mermaidObserver = null;

  // =========================================================================
  // Initialization
  // =========================================================================

  function init() {
    renderSidebar();
    updateProgressUI();
    updateThemeIcon();
    if (window.innerWidth <= 860) {
      setSidebarCollapsed(true);
    }
    if (window.innerWidth <= 1024) {
      appShell.classList.add("toc-collapsed");
      if (tocToggleBtn) tocToggleBtn.setAttribute("aria-expanded", "false");
    }
    setupEventListeners();
    setupDialogOutsideClickFallback();

    window.addEventListener("hashchange", handleRouteChange);
    handleRouteChange();
  }

  function loadReadPages() {
    try {
      const raw = localStorage.getItem(STORAGE_READ_KEY);
      const arr = raw ? JSON.parse(raw) : [];
      return new Set(Array.isArray(arr) ? arr : []);
    } catch (_) {
      return new Set();
    }
  }

  function saveReadPages() {
    try {
      localStorage.setItem(STORAGE_READ_KEY, JSON.stringify([...readPages]));
    } catch (_) {}
  }

  // =========================================================================
  // Theme Management
  // =========================================================================

  function getEffectiveTheme() {
    const meta = document.querySelector('meta[name="color-scheme"]');
    const content = meta ? meta.content : "light dark";
    if (content === "dark") return "dark";
    if (content === "light") return "light";
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function updateThemeIcon() {
    const effective = getEffectiveTheme();
    document.documentElement.dataset.theme = effective;
    document.documentElement.style.colorScheme = effective;
    themeIcon.textContent = effective === "dark" ? "☀" : "☾";
    const themeLabel = document.getElementById("theme-label");
    if (themeLabel) themeLabel.textContent = effective === "dark" ? "Light" : "Dark";
    themeToggleBtn.title = `Current: ${effective} mode (click to switch)`;
  }

  function toggleTheme() {
    const effective = getEffectiveTheme();
    const target = effective === "dark" ? "light" : "dark";
    const systemDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    const systemScheme = systemDark ? "dark" : "light";

    const meta = document.querySelector('meta[name="color-scheme"]');
    if (target === systemScheme) {
      try { localStorage.removeItem(STORAGE_THEME_KEY); } catch (_) {}
      if (meta) meta.content = "light dark";
    } else {
      try { localStorage.setItem(STORAGE_THEME_KEY, target); } catch (_) {}
      if (meta) meta.content = target;
    }
    updateThemeIcon();
    if (currentPageData) {
      renderMermaidDiagrams();
    }
  }

  function setActiveTrack(trackId, navigateToDefault = false) {
    if (!trackId) trackId = "dsa";
    const changed = currentTrack !== trackId;
    currentTrack = trackId;

    if (trackTabsEl) {
      for (const btn of trackTabsEl.querySelectorAll(".track-tab")) {
        const isSel = btn.dataset.track === trackId;
        btn.classList.toggle("active", isSel);
        btn.setAttribute("aria-selected", String(isSel));
      }
    }

    if (changed || !sidebarNav.children.length) {
      renderSidebar();
      updateProgressUI();
      if (currentPageId) highlightActiveSidebarLink(currentPageId);
    }

    if (navigateToDefault) {
      const trackInfo = (INDEX.tracks || []).find((t) => t.id === trackId);
      const targetId = trackInfo?.defaultPageId || INDEX.defaultPageId;
      if (targetId && targetId !== currentPageId) {
        window.location.hash = `#/page/${encodeURIComponent(targetId)}`;
      }
    }
  }

  // =========================================================================
  // Sidebar Rendering & Navigation
  // =========================================================================

  function renderSidebar() {
    const frag = document.createDocumentFragment();
    const visibleGroups = INDEX.groups.filter((g) => (g.track || "dsa") === currentTrack);

    for (const group of visibleGroups) {
      const details = document.createElement("details");
      details.className = "nav-group";
      details.dataset.groupId = group.id;
      if (group.defaultOpen) openSidebarGroups.add(group.id);
      details.open = openSidebarGroups.has(group.id);
      details.addEventListener("toggle", () => {
        if (details.open) openSidebarGroups.add(group.id);
        else openSidebarGroups.delete(group.id);
      });

      const summary = document.createElement("summary");
      summary.className = "nav-group-summary";
      summary.title = group.title;
      summary.innerHTML = `<span class="nav-group-label"><span>${escapeHtml(group.icon || "")}</span><span>${escapeHtml(group.title)}</span></span>`;

      if (group.overviewPageId && INDEX.pages[group.overviewPageId]) {
        const overviewLink = document.createElement("a");
        overviewLink.className = "nav-overview-pill";
        overviewLink.href = `#/page/${encodeURIComponent(group.overviewPageId)}`;
        overviewLink.dataset.overviewId = group.overviewPageId;
        overviewLink.textContent = "Guide";
        overviewLink.title = `Open ${group.title} overview`;
        overviewLink.addEventListener("click", (e) => {
          e.stopPropagation();
        });
        summary.appendChild(overviewLink);
      }

      details.appendChild(summary);

      if (group.items && group.items.length > 0) {
        details.appendChild(buildNavList(group.items));
      }

      if (group.subgroups && group.subgroups.length > 0) {
        for (const sub of group.subgroups) {
          const subDetails = document.createElement("details");
          subDetails.className = "nav-subgroup";
          subDetails.dataset.subgroupId = sub.id;
          subDetails.open = openSidebarGroups.has(sub.id);
          subDetails.addEventListener("toggle", () => {
            if (subDetails.open) openSidebarGroups.add(sub.id);
            else openSidebarGroups.delete(sub.id);
          });

          const subSummary = document.createElement("summary");
          subSummary.className = "nav-subgroup-summary";
          subSummary.textContent = sub.title;
          subSummary.title = sub.title;
          subDetails.appendChild(subSummary);
          subDetails.appendChild(buildNavList(sub.items));
          details.appendChild(subDetails);
        }
      }

      frag.appendChild(details);
    }

    sidebarNav.innerHTML = "";
    sidebarNav.appendChild(frag);
  }

  function buildNavList(pageIds) {
    const ul = document.createElement("ul");
    ul.className = "nav-items";

    for (const pid of pageIds) {
      const meta = INDEX.pages[pid];
      if (!meta) continue;
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.className = "nav-link";
      a.href = `#/page/${pid}`;
      a.dataset.pageId = pid;
      const displayLabel = meta.navTitle || meta.title;
      a.title = displayLabel !== meta.title ? `${displayLabel} — ${meta.title}` : `${meta.title} (${meta.path})`;

      const labelSpan = document.createElement("span");
      labelSpan.className = "nav-link-text";
      labelSpan.textContent = meta.navTitle || meta.title;
      a.appendChild(labelSpan);

      if (meta.type === "ipynb") {
        const badge = document.createElement("span");
        badge.className = "nav-badge-nb";
        badge.textContent = "ipynb";
        a.appendChild(badge);
      }

      const check = document.createElement("span");
      check.className = "nav-read-check";
      check.textContent = readPages.has(pid) ? "✓" : "";
      a.appendChild(check);

      li.appendChild(a);
      ul.appendChild(li);
    }
    return ul;
  }

  function highlightActiveSidebarLink(pageId) {
    for (const el of sidebarNav.querySelectorAll(".nav-link.active, .nav-overview-pill.active")) {
      el.classList.remove("active");
    }

    const active = sidebarNav.querySelector(`.nav-link[data-page-id="${CSS.escape(pageId)}"]`);
    if (active) {
      active.classList.add("active");
      let parent = active.parentElement;
      while (parent && parent !== sidebarNav) {
        if (parent.tagName === "DETAILS") parent.open = true;
        parent = parent.parentElement;
      }
      requestAnimationFrame(() => {
        active.scrollIntoView({ block: "center", behavior: "smooth" });
      });
    }

    const activePill = sidebarNav.querySelector(`.nav-overview-pill[data-overview-id="${CSS.escape(pageId)}"]`);
    if (activePill) {
      activePill.classList.add("active");
      const parentDetails = activePill.closest("details");
      if (parentDetails) parentDetails.open = true;
    }
  }

  function updateProgressUI() {
    const trackPages = Object.values(INDEX.pages).filter((p) => (p.track || "dsa") === currentTrack);
    const total = trackPages.length || INDEX.totalPages || Object.keys(INDEX.pages).length;
    const count = trackPages.filter((p) => readPages.has(p.id)).length;
    const pct = total > 0 ? Math.round((count / total) * 100) : 0;

    progressCount.textContent = `${count} / ${total} (${pct}%)`;
    progressFill.style.width = `${pct}%`;
    progressTrack.setAttribute("aria-valuenow", String(pct));

    // Update sidebar checkmarks
    for (const el of sidebarNav.querySelectorAll(".nav-link")) {
      const pid = el.dataset.pageId;
      const chk = el.querySelector(".nav-read-check");
      if (chk) chk.textContent = readPages.has(pid) ? "✓" : "";
    }

    updateMarkReadButton();
  }

  function updateMarkReadButton() {
    if (!currentPageId) return;
    const isRead = readPages.has(currentPageId);
    markReadBtn.classList.toggle("is-read", isRead);
    markReadBtn.querySelector(".mark-read-label").textContent = isRead ? "Read ✓" : "Mark as Read";
  }

  // =========================================================================
  // Routing & Page Loading (HTTP fetch + file:// script fallback)
  // =========================================================================

  function parseRoute() {
    const hash = window.location.hash || "";
    const m = hash.match(/^#\/page\/([^#]+)(?:#(.+))?$/);
    if (m) {
      return { pageId: decodeURIComponent(m[1]), anchor: m[2] ? decodeURIComponent(m[2]) : null };
    }
    if (hash && hash !== "#" && hash !== "#/" && !hash.startsWith("#/")) {
      return { pageId: currentPageId || INDEX.defaultPageId, anchor: decodeURIComponent(hash.slice(1)) };
    }
    return { pageId: INDEX.defaultPageId, anchor: null };
  }

  async function handleRouteChange() {
    const { pageId, anchor } = parseRoute();
    if (!pageId || !INDEX.pages[pageId]) {
      articleContainer.innerHTML = `<div class="prose"><h1>Page Not Found</h1><p>Could not find page <code>${escapeHtml(pageId || "")}</code>.</p></div>`;
      return;
    }

    if (window.innerWidth <= 860 && !appShell.classList.contains("sidebar-collapsed")) {
      // Close mobile drawer on navigation
      setSidebarCollapsed(true);
    }

    if (currentPageId !== pageId) {
      const pageMeta = INDEX.pages[pageId];
      if (pageMeta.track && pageMeta.track !== currentTrack) {
        setActiveTrack(pageMeta.track, false);
      }
      currentPageId = pageId;
      highlightActiveSidebarLink(pageId);
      updateMarkReadButton();
      topbarBreadcrumb.textContent = pageMeta.path;
      articleContainer.innerHTML = `<div class="loading-state">Loading ${escapeHtml(pageMeta.title)}…</div>`;

      try {
        const data = await loadPageData(pageId);
        currentPageData = data;
        renderPage(data);
      } catch (err) {
        articleContainer.innerHTML = `<div class="prose"><h1>Error Loading Page</h1><p>${escapeHtml(String(err))}</p><p>Try running: <code>python -m http.server 8000 --directory docs</code></p></div>`;
        return;
      }
    }

    if (anchor) {
      requestAnimationFrame(() => scrollToAnchor(anchor));
    } else {
      window.scrollTo({ top: 0, behavior: "instant" });
    }
  }

  async function loadPageData(pageId) {
    if (pageCache.has(pageId)) return pageCache.get(pageId);

    if (window.location.protocol !== "file:") {
      try {
        const resp = await fetch(`pages/${encodeURIComponent(pageId)}.json?v=${ASSET_VERSION}`);
        if (resp.ok) {
          const data = await resp.json();
          pageCache.set(pageId, data);
          return data;
        }
      } catch (_) {
        // Fall through to script loader
      }
    }

    return new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = `pages/${encodeURIComponent(pageId)}.js?v=${ASSET_VERSION}`;
      window.__WIKI_PAGE_CALLBACK__ = (data) => {
        delete window.__WIKI_PAGE_CALLBACK__;
        script.remove();
        pageCache.set(pageId, data);
        resolve(data);
      };
      script.onerror = () => {
        delete window.__WIKI_PAGE_CALLBACK__;
        script.remove();
        reject(new Error(`Failed to load pages/${pageId}.js`));
      };
      document.head.appendChild(script);
    });
  }

  // =========================================================================
  // Page Rendering (Markdown & Notebook)
  // =========================================================================

  function renderPage(data) {
    document.title = `${data.title} — DSA Master Curriculum Wiki`;

    if (data.type === "ipynb") {
      renderNotebookPage(data);
    } else {
      const html = renderMarkdown(data.content, data.path);
      articleContainer.innerHTML = `<div class="prose">${html}</div>`;
      groupAdjacentLanguageTabs(articleContainer);
    }

    bindCodeCopyButtons(articleContainer);
    articleContainer.querySelectorAll('a[href^="#/page/"]').forEach((link) => {
      link.addEventListener("click", (e) => {
        const href = link.getAttribute("href") || "";
        const m = href.match(/^#\/page\/([^#]+)#(.+)$/);
        if (m && decodeURIComponent(m[1]) === currentPageId) {
          e.preventDefault();
          const targetAnchor = decodeURIComponent(m[2]);
          if (window.location.hash !== href) {
            history.pushState(null, "", href);
          }
          scrollToAnchor(targetAnchor);
        }
      });
    });
    buildToc(data.headings || []);
    updateBottomPager(data);
    renderMermaidDiagrams();
  }

  function updateBottomPager(data) {
    if (data.prevId && INDEX.pages[data.prevId]) {
      pagerPrev.disabled = false;
      pagerPrev.dataset.targetId = data.prevId;
      pagerPrevTitle.textContent = INDEX.pages[data.prevId].title;
    } else {
      pagerPrev.disabled = true;
      pagerPrev.dataset.targetId = "";
      pagerPrevTitle.textContent = "Start";
    }

    if (data.nextId && INDEX.pages[data.nextId]) {
      pagerNext.disabled = false;
      pagerNext.dataset.targetId = data.nextId;
      pagerNextTitle.textContent = INDEX.pages[data.nextId].title;
    } else {
      pagerNext.disabled = true;
      pagerNext.dataset.targetId = "";
      pagerNextTitle.textContent = "End";
    }
  }

  // =========================================================================
  // Markdown Renderer (Zero-Dependency)
  // =========================================================================

  function renderMarkdown(mdText, pagePath) {
    if (!mdText) return "";

    // Normalize line endings
    let src = mdText.replace(/\r\n?/g, "\n");

    // Preserve <details>...</details> blocks by extracting and rendering inner markdown
    const detailsStore = [];
    src = src.replace(/<details\b([^>]*)>([\s\S]*?)<\/details>/gi, (_, attrs, inner) => {
      let summaryHtml = "Details";
      let bodyMd = inner;
      const sumMatch = inner.match(/<summary\b[^>]*>([\s\S]*?)<\/summary>/i);
      if (sumMatch) {
        summaryHtml = sumMatch[1].trim();
        bodyMd = inner.replace(sumMatch[0], "");
      }
      const renderedBody = renderMarkdown(bodyMd.trim(), pagePath);
      const token = `\n\n@@DETAILS_${detailsStore.length}@@\n\n`;
      detailsStore.push(`<details${attrs}><summary>${summaryHtml}</summary><div class="details-body">${renderedBody}</div></details>`);
      return token;
    });

    const lines = src.split("\n");
    const out = [];
    let i = 0;
    const slugCounts = {};

    while (i < lines.length) {
      const line = lines[i];
      const trimmed = line.trim();

      if (!trimmed) {
        i++;
        continue;
      }

      // Details placeholder
      const detMatch = trimmed.match(/^@@DETAILS_(\d+)@@$/);
      if (detMatch) {
        out.push(detailsStore[Number(detMatch[1])]);
        i++;
        continue;
      }

      // Fenced code block
      const fenceMatch = line.match(/^(\s*)```([^\s`]*)(.*)$/);
      if (fenceMatch) {
        const lang = (fenceMatch[2] || "").toLowerCase();
        const codeLines = [];
        i++;
        while (i < lines.length && !/^\s*```\s*$/.test(lines[i])) {
          codeLines.push(lines[i]);
          i++;
        }
        i++; // consume closing ```
        const codeStr = codeLines.join("\n");
        if (lang === "mermaid") {
          out.push(buildMermaidCard(codeStr));
        } else {
          out.push(buildCodeCard(codeStr, lang));
        }
        continue;
      }

      // Horizontal rule
      if (/^(\*{3,}|-{3,}|_{3,})\s*$/.test(trimmed)) {
        out.push("<hr>");
        i++;
        continue;
      }

      // Heading
      const headMatch = trimmed.match(/^(#{1,6})\s+(.+)$/);
      if (headMatch) {
        const level = headMatch[1].length;
        const rawHeading = headMatch[2].replace(/\s+#+\s*$/, "");
        const slug = makeHeadingSlug(rawHeading, slugCounts);
        out.push(`<h${level} id="${escapeHtml(slug)}">${renderInline(rawHeading, pagePath)}</h${level}>`);
        i++;
        continue;
      }

      // Blockquote / GitHub Alert
      if (trimmed.startsWith(">")) {
        const quoteLines = [];
        while (i < lines.length && lines[i].trim().startsWith(">")) {
          quoteLines.push(lines[i].trim().replace(/^>\s?/, ""));
          i++;
        }
        const firstLine = quoteLines[0] || "";
        const alertMatch = firstLine.match(/^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$/i);
        if (alertMatch) {
          const kind = alertMatch[1].toLowerCase();
          const restFirst = alertMatch[2] ? alertMatch[2] + "\n" : "";
          const innerHtml = renderMarkdown(restFirst + quoteLines.slice(1).join("\n"), pagePath);
          out.push(`<div class="alert alert-${kind}"><div class="alert-title">${kind.toUpperCase()}</div>${innerHtml}</div>`);
        } else {
          const innerHtml = renderMarkdown(quoteLines.join("\n"), pagePath);
          out.push(`<blockquote>${innerHtml}</blockquote>`);
        }
        continue;
      }

      // Table
      if (trimmed.includes("|") && i + 1 < lines.length && /^\s*\|?(\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$/.test(lines[i + 1])) {
        const headerCells = splitTableRow(lines[i]);
        const alignCells = splitTableRow(lines[i + 1]).map((c) => {
          const s = c.trim();
          if (s.startsWith(":") && s.endsWith(":")) return "center";
          if (s.endsWith(":")) return "right";
          return "left";
        });
        i += 2;
        const bodyRows = [];
        while (i < lines.length && lines[i].trim().includes("|") && !lines[i].trim().startsWith("```")) {
          bodyRows.push(splitTableRow(lines[i]));
          i++;
        }
        let tableHtml = `<div class="table-wrap"><table><thead><tr>`;
        headerCells.forEach((cell, idx) => {
          const align = alignCells[idx] || "left";
          tableHtml += `<th style="text-align:${align}">${renderInline(cell, pagePath)}</th>`;
        });
        tableHtml += `</tr></thead><tbody>`;
        for (const row of bodyRows) {
          tableHtml += `<tr>`;
          for (let c = 0; c < headerCells.length; c++) {
            const align = alignCells[c] || "left";
            tableHtml += `<td style="text-align:${align}">${renderInline(row[c] || "", pagePath)}</td>`;
          }
          tableHtml += `</tr>`;
        }
        tableHtml += `</tbody></table></div>`;
        out.push(tableHtml);
        continue;
      }

      // Unordered or Ordered List
      if (/^\s*([-*+]|\d+\.)\s+/.test(line)) {
        const isOrdered = /^\s*\d+\.\s+/.test(line);
        const tag = isOrdered ? "ol" : "ul";
        const listItems = [];
        while (i < lines.length && (isOrdered ? /^\s*\d+\.\s+/.test(lines[i]) : /^\s*[-*+]\s+/.test(lines[i]))) {
          let itemText = lines[i].trim().replace(isOrdered ? /^\d+\.\s+/ : /^[-*+]\s+/, "");
          const subBullets = [];
          i++;
          // Continuation lines (plain text before any indented sub-bullets)
          while (
            i < lines.length &&
            lines[i].trim() !== "" &&
            !/^\s*([-*+]|\d+\.)\s+/.test(lines[i]) &&
            !/^\s*(#{1,6}\s|```|>|\|)/.test(lines[i])
          ) {
            itemText += " " + lines[i].trim();
            i++;
          }
          // Indented sub-bullets (including across blank lines)
          while (
            i < lines.length &&
            (/^\s{2,}[-*+]\s+/.test(lines[i]) || (!lines[i].trim() && i + 1 < lines.length && /^\s{2,}[-*+]\s+/.test(lines[i + 1])))
          ) {
            if (lines[i].trim()) {
              subBullets.push(lines[i].trim().replace(/^[-*+]\s+/, ""));
            }
            i++;
          }
          const nested = subBullets.length
            ? `<div class="sub-items">${subBullets.map((sb) => `<div class="sub-item">${renderInline(sb, pagePath)}</div>`).join("")}</div>`
            : "";
          // Task list checkbox
          const taskMatch = itemText.match(/^\[([ xX])\]\s+([\s\S]+)$/);
          if (taskMatch) {
            const checked = taskMatch[1].toLowerCase() === "x" ? "checked" : "";
            listItems.push(`<li><input type="checkbox" disabled ${checked}> ${renderInline(taskMatch[2], pagePath)}${nested}</li>`);
          } else {
            listItems.push(`<li>${renderInline(itemText, pagePath)}${nested}</li>`);
          }
        }
        out.push(`<${tag}>${listItems.join("")}</${tag}>`);
        continue;
      }

      // Paragraph
      const paraLines = [];
      while (
        i < lines.length &&
        lines[i].trim() !== "" &&
        !/^(\s*```|#{1,6}\s|>|\s*([-*+]|\d+\.)\s+|@@DETAILS_\d+@@)/.test(lines[i]) &&
        !/^(\*{3,}|-{3,}|_{3,})\s*$/.test(lines[i].trim())
      ) {
        paraLines.push(lines[i]);
        i++;
      }
      if (paraLines.length === 0) {
        // Safety guard: guarantee forward progress on unusual indented/unmatched lines
        out.push(`<p>${renderInline(lines[i], pagePath)}</p>`);
        i++;
      } else {
        out.push(`<p>${renderInline(paraLines.join("\n"), pagePath)}</p>`);
      }
    }

    return out.join("\n");
  }

  function splitTableRow(rowLine) {
    let s = rowLine.trim();
    if (s.startsWith("|")) s = s.slice(1);
    if (s.endsWith("|")) s = s.slice(0, -1);
    return s.split("|").map((c) => c.trim());
  }

  function makeHeadingSlug(rawHeading, slugCounts) {
    const clean = rawHeading
      .replace(/`([^`]+)`/g, "$1")
      .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
      .replace(/[*_~]+/g, "")
      .trim();
    const base = clean.toLowerCase().replace(/[^\w\s-]/g, "").trim().replace(/[\s_]+/g, "-") || "section";
    const count = slugCounts[base] || 0;
    slugCounts[base] = count + 1;
    return count > 0 ? `${base}-${count}` : base;
  }

  function renderInline(text, pagePath) {
    if (!text) return "";

    // Extract inline code spans first so they aren't parsed as markdown
    const codeSpans = [];
    let s = text.replace(/`([^`]+)`/g, (_, code) => {
      const idx = codeSpans.length;
      codeSpans.push(`<code>${escapeHtml(code)}</code>`);
      return `@@CODE_${idx}@@`;
    });

    // Escape remaining HTML characters
    s = escapeHtml(s);

    // Images: ![alt](url)
    s = s.replace(/!\[([^\]]*)\]\(([^)\s]+)(?:\s+&quot;([^&]*)&quot;)?\)/g, (_, alt, url, title) => {
      const titleAttr = title ? ` title="${title}"` : "";
      return `<img src="${url}" alt="${alt}" loading="lazy"${titleAttr}>`;
    });

    // Links: [label](url)
    s = s.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, label, rawUrl) => {
      const url = rawUrl.trim();
      const resolved = resolveInternalLink(pagePath, url);
      if (resolved) {
        return `<a href="${resolved}">${label}</a>`;
      }
      if (/^https?:\/\//i.test(url)) {
        return `<a href="${url}" target="_blank" rel="noopener noreferrer">${label}</a>`;
      }
      return `<a href="${url}">${label}</a>`;
    });

    // Bold & Italic
    s = s.replace(/\*\*\*([^*]+)\*\*\*/g, "<strong><em>$1</em></strong>");
    s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/\*([^*\n]+)\*/g, "<em>$1</em>");
    s = s.replace(/~~([^~]+)~~/g, "<del>$1</del>");

    // Line breaks
    s = s.replace(/  \n/g, "<br>");

    // Restore code spans
    s = s.replace(/@@CODE_(\d+)@@/g, (_, idx) => codeSpans[Number(idx)]);
    return s;
  }

  function resolveInternalLink(currentPath, href) {
    if (!href || /^(https?:|mailto:|tel:|data:)/i.test(href)) return null;
    if (href.startsWith("#")) {
      const pid = INDEX.pathToId[currentPath] || currentPageId;
      if (!pid) return href;
      return `#/page/${encodeURIComponent(pid)}#${encodeURIComponent(href.slice(1))}`;
    }

    const [pathPart, hashPart] = href.split("#");
    if (!pathPart) return null;

    const baseDir = currentPath.includes("/") ? currentPath.slice(0, currentPath.lastIndexOf("/")) : "";
    const combined = baseDir ? `${baseDir}/${pathPart}` : pathPart;
    const parts = combined.split("/");
    const norm = [];
    for (const p of parts) {
      if (!p || p === ".") continue;
      if (p === "..") norm.pop();
      else norm.push(p);
    }
    const normalizedPath = decodeURIComponent(norm.join("/"));
    const targetId = INDEX.pathToId[normalizedPath];
    if (!targetId) return null;

    return hashPart ? `#/page/${targetId}#${encodeURIComponent(hashPart)}` : `#/page/${targetId}`;
  }

  // =========================================================================
  // Built-in Offline Syntax Highlighter + Line Gutters + Language Tabs
  // =========================================================================

  const LANG_KEYWORDS = {
    python: new Set(["False","None","True","and","as","assert","async","await","break","class","continue","def","del","elif","else","except","finally","for","from","global","if","import","in","is","lambda","nonlocal","not","or","pass","raise","return","try","while","with","yield","match","case"]),
    csharp: new Set(["abstract","as","base","bool","break","byte","case","catch","char","checked","class","const","continue","decimal","default","delegate","do","double","else","enum","event","explicit","extern","false","finally","fixed","float","for","foreach","goto","if","implicit","in","int","interface","internal","is","lock","long","namespace","new","null","object","operator","out","override","params","private","protected","public","readonly","record","ref","return","sbyte","sealed","short","sizeof","stackalloc","static","string","struct","switch","this","throw","true","try","typeof","uint","ulong","unchecked","unsafe","ushort","using","var","virtual","void","volatile","while","async","await","yield","required","init"]),
    java: new Set(["abstract","assert","boolean","break","byte","case","catch","char","class","const","continue","default","do","double","else","enum","extends","final","finally","float","for","goto","if","implements","import","instanceof","int","interface","long","native","new","null","package","private","protected","public","return","short","static","strictfp","super","switch","synchronized","this","throw","throws","transient","try","void","volatile","while","true","false","var","record"]),
    cpp: new Set(["alignas","alignof","and","auto","bool","break","case","catch","char","class","const","constexpr","continue","default","delete","do","double","else","enum","explicit","extern","false","float","for","friend","goto","if","inline","int","long","mutable","namespace","new","noexcept","nullptr","operator","private","protected","public","register","return","short","signed","sizeof","static","struct","switch","template","this","throw","true","try","typedef","typename","union","unsigned","using","virtual","void","volatile","while","std","vector","string"]),
    bash: new Set(["if","then","else","elif","fi","for","while","do","done","case","esac","function","return","export","local","echo","exit","cd","ls","python","py","dotnet","git","powershell"]),
    javascript: new Set(["async","await","break","case","catch","class","const","continue","debugger","default","delete","do","else","export","extends","false","finally","for","function","if","import","in","instanceof","let","new","null","return","super","switch","this","throw","true","try","typeof","undefined","var","void","while","with","yield"]),
  };

  function normalizeLang(lang) {
    const l = (lang || "").toLowerCase();
    if (l === "py") return "python";
    if (l === "cs" || l === "c#") return "csharp";
    if (l === "c++" || l === "cc" || l === "cxx") return "cpp";
    if (l === "sh" || l === "zsh" || l === "shell" || l === "powershell" || l === "ps1") return "bash";
    if (l === "js" || l === "ts" || l === "typescript") return "javascript";
    return l;
  }

  const LANG_TYPES = {
    python: /^(int|str|float|bool|list|dict|set|tuple|bytes|object|None|Any|Optional|Union|List|Dict|Set|Tuple|Callable|Sequence|Iterable|Iterator|Generator|deque|defaultdict|Counter|OrderedDict|Heap|Protocol|ABC|Exception|ValueError|TypeError|KeyError|IndexError|RuntimeError|len|range|enumerate|zip|map|filter|sorted|reversed|min|max|sum|abs|all|any|isinstance|print|input|ord|chr|heapq|bisect|math|collections|threading|asyncio|dataclasses|dataclass|field)$/,
    csharp: /^(int|long|short|byte|sbyte|uint|ulong|ushort|float|double|decimal|bool|char|string|object|void|dynamic|Span|ReadOnlySpan|Memory|ReadOnlyMemory|List|Dictionary|HashSet|SortedSet|SortedDictionary|Queue|Stack|PriorityQueue|LinkedList|ConcurrentDictionary|ConcurrentQueue|ConcurrentBag|ReaderWriterLockSlim|SemaphoreSlim|Interlocked|Task|ValueTask|CancellationToken|StringBuilder|ArgumentNullException|InvalidOperationException|KeyNotFoundException|Exception|IEnumerable|IReadOnlyList|IList|IDictionary|IComparable|IDisposable|Console|Math|Array|Enumerable|Guid|DateTime|TimeSpan)$/,
    java: /^(int|long|short|byte|float|double|boolean|char|void|String|Integer|Long|Double|Boolean|Character|Object|List|ArrayList|LinkedList|Map|HashMap|TreeMap|Set|HashSet|TreeSet|Queue|Deque|ArrayDeque|PriorityQueue|Stack|StringBuilder|Math|Arrays|Collections|System|Exception|RuntimeException|Optional|Stream)$/,
    cpp: /^(int|long|short|char|float|double|bool|void|size_t|string|vector|unordered_map|map|unordered_set|set|queue|priority_queue|deque|stack|pair|tuple|array|unique_ptr|shared_ptr|std|cout|cin|sort|min|max|abs|swap|make_pair)$/,
  };

  function highlightLine(rawLine, lang) {
    const norm = normalizeLang(lang);
    const kwSet = LANG_KEYWORDS[norm];
    const typeRegex = LANG_TYPES[norm];
    const isHashComment = norm === "python" || norm === "bash";

    // Single-pass tokenizer on raw text so HTML entities are never corrupted
    const tokenPattern = norm === "json"
      ? /("(?:\\.|[^"\\])*")(\s*:)?|\b(true|false|null)\b|\b(-?\d+(?:\.\d+)?)\b/g
      : isHashComment
        ? /(#.*$)|((?:f|r|b|fr|rf)?(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'))|(^\s*@[A-Za-z_][\w.]*)|\b(\d+(?:\.\d+)?)\b|\b([A-Za-z_]\w*)(?=\s*\()|\b([A-Za-z_]\w*)\b/g
        : /(\/\/.*$)|((?:\$|@|\$@|@\$)?(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'))|(\[[A-Za-z_][\w(),\s="']*\])|\b(\d+(?:\.\d+)?)\b|\b([A-Za-z_]\w*)(?=\s*\()|\b([A-Za-z_]\w*)\b/g;

    let out = "";
    let lastIdx = 0;
    let m;

    while ((m = tokenPattern.exec(rawLine)) !== null) {
      if (m.index > lastIdx) {
        out += escapeHtml(rawLine.slice(lastIdx, m.index));
      }

      if (norm === "json") {
        if (m[1]) {
          const cls = m[2] ? "tok-t" : "tok-s";
          out += `<span class="${cls}">${escapeHtml(m[1])}</span>${escapeHtml(m[2] || "")}`;
        } else if (m[3]) {
          out += `<span class="tok-k">${escapeHtml(m[3])}</span>`;
        } else if (m[4]) {
          out += `<span class="tok-n">${escapeHtml(m[4])}</span>`;
        }
      } else {
        if (m[1]) {
          out += `<span class="tok-c">${escapeHtml(m[1])}</span>`;
        } else if (m[2]) {
          out += `<span class="tok-s">${escapeHtml(m[2])}</span>`;
        } else if (m[3]) {
          out += `<span class="tok-d">${escapeHtml(m[3])}</span>`;
        } else if (m[4]) {
          out += `<span class="tok-n">${escapeHtml(m[4])}</span>`;
        } else if (m[5]) {
          const fn = m[5];
          if (kwSet && kwSet.has(fn)) {
            out += `<span class="tok-k">${escapeHtml(fn)}</span>`;
          } else if (typeRegex && typeRegex.test(fn)) {
            out += `<span class="tok-t">${escapeHtml(fn)}</span>`;
          } else {
            out += `<span class="tok-f">${escapeHtml(fn)}</span>`;
          }
        } else if (m[6]) {
          const word = m[6];
          if (kwSet && kwSet.has(word)) {
            out += `<span class="tok-k">${escapeHtml(word)}</span>`;
          } else if (typeRegex && typeRegex.test(word)) {
            out += `<span class="tok-t">${escapeHtml(word)}</span>`;
          } else {
            out += escapeHtml(word);
          }
        }
      }
      lastIdx = tokenPattern.lastIndex;
    }

    if (lastIdx < rawLine.length) {
      out += escapeHtml(rawLine.slice(lastIdx));
    }
    return out;
  }

  function renderCodeLinesHtml(codeStr, lang) {
    const lines = codeStr.split("\n");
    return lines
      .map((line, idx) => {
        const hl = highlightLine(line, lang);
        return `<span class="code-line"><span class="code-ln">${idx + 1}</span><span class="code-lc">${hl || " "}</span></span>`;
      })
      .join("");
  }

  function displayLangLabel(lang) {
    const norm = normalizeLang(lang);
    const map = {
      python: "Python",
      csharp: "C#",
      java: "Java",
      cpp: "C++",
      json: "JSON",
      bash: "Bash",
      javascript: "JavaScript",
    };
    return map[norm] || (lang ? lang.toUpperCase() : "TEXT");
  }

  function buildCodeCard(codeStr, lang) {
    const norm = normalizeLang(lang);
    const encoded = encodeURIComponent(codeStr);

    // Render untagged / text / ascii blocks as clean ASCII visual cards (no line-number gutter)
    if (!norm || norm === "text" || norm === "ascii" || norm === "plaintext") {
      const maxLen = Math.max(40, codeStr.split("\n").reduce((m, l) => Math.max(m, l.length), 0));
      return `
        <div class="ascii-diagram-card" style="--ascii-cols: ${maxLen};" data-raw="${encoded}">
          <div class="code-header">
            <span class="code-lang-badge">Visual / Diagram</span>
            <button type="button" class="copy-btn">Copy</button>
          </div>
          <pre class="ascii-pre"><code>${escapeHtml(codeStr)}</code></pre>
        </div>
      `;
    }

    const label = displayLangLabel(lang);
    const runBtns = norm === "python"
      ? `<button type="button" class="tool-btn snippet-edit-btn" title="Edit code & stdin input">✎ Try / Input</button>
         <button type="button" class="btn-primary-flat snippet-run-btn" title="Run Python in browser">▶ Run</button>`
      : "";
    return `
      <div class="code-block-card" data-lang="${escapeHtml(norm)}" data-raw="${encoded}">
        <div class="code-header">
          <span class="code-lang-badge">${escapeHtml(label)}</span>
          <div class="code-header-actions">
            ${runBtns}
            <button type="button" class="copy-btn">Copy</button>
          </div>
        </div>
        <pre><code>${renderCodeLinesHtml(codeStr, lang)}</code></pre>
      </div>
    `;
  }

  function groupAdjacentLanguageTabs(container) {
    const prose = container.querySelector(".prose");
    if (!prose) return;

    const children = Array.from(prose.children);
    let idx = 0;
    while (idx < children.length) {
      const el = children[idx];
      if (!el.classList.contains("code-block-card")) {
        idx++;
        continue;
      }

      const group = [el];
      let cursor = idx + 1;
      while (cursor < children.length) {
        const next = children[cursor];
        if (next.classList.contains("code-block-card")) {
          const prevLang = group[group.length - 1].dataset.lang;
          const nextLang = next.dataset.lang;
          if (prevLang !== nextLang) {
            group.push(next);
            cursor++;
            continue;
          }
        }
        break;
      }

      if (group.length >= 2) {
        const tabCard = document.createElement("div");
        tabCard.className = "code-tabs-card";

        const header = document.createElement("div");
        header.className = "code-header";

        const tabBar = document.createElement("div");
        tabBar.className = "code-tabs-bar";

        const actionsWrap = document.createElement("div");
        actionsWrap.className = "code-header-actions";

        const hasPython = group.some((c) => c.dataset.lang === "python");
        let snippetEditBtn = null;
        let snippetRunBtn = null;
        if (hasPython) {
          snippetEditBtn = document.createElement("button");
          snippetEditBtn.type = "button";
          snippetEditBtn.className = "tool-btn snippet-edit-btn";
          snippetEditBtn.textContent = "✎ Try / Input";
          snippetEditBtn.title = "Edit Python & stdin input";

          snippetRunBtn = document.createElement("button");
          snippetRunBtn.type = "button";
          snippetRunBtn.className = "btn-primary-flat snippet-run-btn";
          snippetRunBtn.textContent = "▶ Run";
          snippetRunBtn.title = "Run Python in browser";

          actionsWrap.appendChild(snippetEditBtn);
          actionsWrap.appendChild(snippetRunBtn);
        }

        const copyBtn = document.createElement("button");
        copyBtn.type = "button";
        copyBtn.className = "copy-btn";
        copyBtn.textContent = "Copy";
        actionsWrap.appendChild(copyBtn);

        header.appendChild(tabBar);
        header.appendChild(actionsWrap);
        tabCard.appendChild(header);

        const panels = [];
        const updateRunVisibility = (activeLang) => {
          const show = activeLang === "python";
          if (snippetEditBtn) snippetEditBtn.hidden = !show;
          if (snippetRunBtn) snippetRunBtn.hidden = !show;
        };

        group.forEach((card, gIdx) => {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = `code-tab-btn${gIdx === 0 ? " active" : ""}`;
          btn.textContent = displayLangLabel(card.dataset.lang);

          const pre = card.querySelector("pre");
          const panel = document.createElement("div");
          panel.className = "code-tab-panel";
          panel.hidden = gIdx !== 0;
          panel.dataset.raw = card.dataset.raw;
          panel.dataset.lang = card.dataset.lang;
          if (pre) panel.appendChild(pre);

          btn.addEventListener("click", () => {
            tabBar.querySelectorAll(".code-tab-btn").forEach((b) => b.classList.remove("active"));
            btn.classList.add("active");
            panels.forEach((p, pIdx) => {
              p.hidden = pIdx !== gIdx;
            });
            tabCard.dataset.activeRaw = panel.dataset.raw;
            updateRunVisibility(panel.dataset.lang);
          });

          tabBar.appendChild(btn);
          panels.push(panel);
          tabCard.appendChild(panel);
        });

        tabCard.dataset.activeRaw = panels[0].dataset.raw;
        updateRunVisibility(panels[0].dataset.lang);
        el.replaceWith(tabCard);
        for (let k = 1; k < group.length; k++) {
          group[k].remove();
        }
        idx = cursor;
      } else {
        idx++;
      }
    }
  }

  function bindCodeCopyButtons(container) {
    container.querySelectorAll(".copy-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const tabCard = btn.closest(".code-tabs-card");
        const blockCard = btn.closest(".code-block-card");
        const raw = tabCard ? tabCard.dataset.activeRaw : blockCard ? blockCard.dataset.raw : (btn.closest(".ascii-diagram-card")?.dataset.raw || "");
        if (!raw) return;
        try {
          await navigator.clipboard.writeText(decodeURIComponent(raw));
          btn.textContent = "Copied ✓";
          setTimeout(() => { btn.textContent = "Copy"; }, 1400);
        } catch (_) {}
      });
    });

    // Attach interactive Python snippet runner (with edit & stdin input)
    container.querySelectorAll(".snippet-run-btn").forEach((runBtn) => {
      const card = runBtn.closest(".code-tabs-card, .code-block-card");
      if (!card || card.dataset.runnerBound === "1") return;
      card.dataset.runnerBound = "1";

      const editBtn = card.querySelector(".snippet-edit-btn");
      let runnerBox = null;
      let codeTextarea = null;
      let stdinTextarea = null;
      let outWrap = null;

      const getPythonContainer = () => {
        if (card.classList.contains("code-tabs-card")) {
          return card.querySelector('.code-tab-panel[data-lang="python"]');
        }
        return card;
      };

      const ensureRunnerUI = () => {
        if (runnerBox) return;
        const pyContainer = getPythonContainer();
        const rawCode = pyContainer ? decodeURIComponent(pyContainer.dataset.raw || "") : "";

        runnerBox = document.createElement("div");
        runnerBox.className = "snippet-runner-box";
        runnerBox.hidden = true;
        runnerBox.innerHTML = `
          <div class="snippet-runner-section">
            <label class="snippet-label">Python Code (editable — add <code>print(...)</code> or <code>input()</code> to test)</label>
            <textarea class="nb-editor snippet-code-input" spellcheck="false"></textarea>
          </div>
          <div class="snippet-runner-section">
            <label class="snippet-label">Standard Input (<code>stdin</code>, optional)</label>
            <textarea class="nb-editor snippet-stdin-input" rows="2" placeholder="Optional input lines for input() / sys.stdin.read()…" spellcheck="false"></textarea>
          </div>
        `;
        codeTextarea = runnerBox.querySelector(".snippet-code-input");
        stdinTextarea = runnerBox.querySelector(".snippet-stdin-input");
        codeTextarea.value = rawCode;

        outWrap = document.createElement("div");
        outWrap.className = "nb-output-wrap";
        outWrap.hidden = true;

        card.appendChild(runnerBox);
        card.appendChild(outWrap);
      };

      if (editBtn) {
        editBtn.addEventListener("click", () => {
          ensureRunnerUI();
          runnerBox.hidden = !runnerBox.hidden;
          editBtn.textContent = runnerBox.hidden ? "✎ Try / Input" : "Hide Editor";
          if (!runnerBox.hidden) codeTextarea.focus();
        });
      }

      runBtn.addEventListener("click", async () => {
        ensureRunnerUI();
        const code = codeTextarea.value;
        const stdinText = stdinTextarea.value;
        runBtn.disabled = true;
        runBtn.textContent = "Running…";
        const res = await executePythonInPyodide(code, stdinText);
        runBtn.disabled = false;
        runBtn.textContent = "▶ Run";

        outWrap.hidden = false;
        if (res.error) {
          outWrap.innerHTML = `
            <span class="nb-output-badge is-error">OUTPUT · ERROR</span>
            <pre class="nb-output-pre is-error">${escapeHtml(res.output ? res.output + "\n" + res.error : res.error)}</pre>
          `;
        } else {
          const msg = res.output || "(no stdout — click ✎ Try / Input to add print(...) or test inputs)";
          outWrap.innerHTML = `
            <span class="nb-output-badge">OUTPUT</span>
            <pre class="nb-output-pre">${escapeHtml(msg)}</pre>
          `;
        }
      });
    });
  }

  // =========================================================================
  // Mermaid Diagrams + Zoom & Fullscreen Modal
  // =========================================================================

  function buildMermaidCard(codeStr) {
    return `
      <div class="mermaid-card" data-zoom="1">
        <div class="mermaid-toolbar">
          <span>Diagram</span>
          <div class="mermaid-controls">
            <button type="button" class="tool-btn m-zoom-out" title="Zoom out">−</button>
            <span class="zoom-readout">100%</span>
            <button type="button" class="tool-btn m-zoom-in" title="Zoom in">+</button>
            <button type="button" class="tool-btn m-fullscreen" title="Fullscreen">⤢</button>
          </div>
        </div>
        <div class="mermaid-viewport">
          <div class="mermaid-stage">
            <pre class="mermaid-source">${escapeHtml(codeStr)}</pre>
          </div>
        </div>
      </div>
    `;
  }

  function classifyDiagramContext(label) {
    const low = label.toLowerCase();
    if (/error|fail|naive|bottleneck|wrong|slow|invalid|overflow|deadlock|prune|skip|collision/.test(low)) {
      return { cls: "ctxDanger", emoji: "⚠️" };
    }
    if (/valid|success|done|pass|output|result|optimal|fast|cache|hit|code|idiomatic|solution|pass/.test(low)) {
      return { cls: "ctxSuccess", emoji: "✅" };
    }
    if (/decision|check|if|else|branch|condition|compare|guard|probe|is /.test(low)) {
      return { cls: "ctxWarn", emoji: "🔀" };
    }
    if (/scale|extensib|concurr|distribut|lock|thread|shard|replicat|queue|async|db|storage/.test(low)) {
      return { cls: "ctxTeal", emoji: "⚡" };
    }
    if (/start|scope|clarif|input|init|setup|nfr|bound|contract|domain|model|class|state/.test(low)) {
      return { cls: "ctxBlue", emoji: "🎯" };
    }
    return { cls: "ctxIndigo", emoji: "🧩" };
  }

  function hasLeadingEmoji(text) {
    return /^[\u{1F300}-\u{1FAFF}\u2600-\u27BF]/u.test(text.trim());
  }

  function normalizeMermaidForWiki(rawCode, isDark) {
    // Strip inline %%{init: ...}%% directives so the wiki's theme & sizing apply cleanly
    let code = rawCode.replace(/^\s*%%\{[\s\S]*?\}%%\s*/gm, "").trim();

    // Auto-convert wide horizontal flowcharts (4+ nodes) to vertical TD so they fit cleanly in place
    if (/^(flowchart|graph)\s+LR\b/i.test(code)) {
      const arrowCount = (code.match(/-->|==>|-.->/g) || []).length;
      if (arrowCount >= 3 || code.length > 180) {
        code = code.replace(/^(flowchart|graph)\s+LR\b/i, "$1 TD");
      }
    }

    // Add context-based colors & emojis to flowchart/graph nodes without explicit custom styles
    if (/^(flowchart|graph)\s+/i.test(code) && !/classDef\s+/i.test(code)) {
      const subgraphIds = new Set();
      for (const sm of code.matchAll(/\bsubgraph\s+([A-Za-z_][\w-]*)/gi)) {
        subgraphIds.add(sm[1]);
      }

      const nodeClasses = [];
      const seenNodes = new Set();

      code = code.replace(/(^|[^A-Za-z0-9_-])([A-Za-z_][\w-]*)\s*(\["([^"]+)"\]|\{"([^"]+)"\}|\("([^"]+)"\))/gm, (full, prefix, id, bracket, q1, q2, q3) => {
        if (subgraphIds.has(id) || id.toLowerCase() === "subgraph") return full;
        const label = q1 || q2 || q3 || "";
        const ctx = classifyDiagramContext(label);
        if (!seenNodes.has(id) && !new RegExp(`style\\s+${escapeRegex(id)}\\b`).test(code)) {
          seenNodes.add(id);
          nodeClasses.push(`class ${id} ${ctx.cls}`);
        }
        if (hasLeadingEmoji(label)) return full;
        const newLabel = `${ctx.emoji} ${label}`;
        if (q1 !== undefined) return `${prefix}${id}["${newLabel}"]`;
        if (q2 !== undefined) return `${prefix}${id}{"${newLabel}"}`;
        return `${prefix}${id}("${newLabel}")`;
      });

      if (nodeClasses.length > 0) {
        const palette = isDark
          ? [
              "classDef ctxBlue fill:#1b2e4b,stroke:#5b9bd5,color:#e6f0ff",
              "classDef ctxIndigo fill:#272444,stroke:#8b82d6,color:#ecebff",
              "classDef ctxWarn fill:#3a2b12,stroke:#e0a838,color:#fff3d1",
              "classDef ctxSuccess fill:#153624,stroke:#4ade80,color:#e3fce9",
              "classDef ctxDanger fill:#3b181d,stroke:#f87171,color:#ffe4e6",
              "classDef ctxTeal fill:#133538,stroke:#38bdf8,color:#e0f7fa",
            ]
          : [
              "classDef ctxBlue fill:#e8f1fc,stroke:#3b82f6,color:#1e3a8a",
              "classDef ctxIndigo fill:#eeecfc,stroke:#6366f1,color:#312e81",
              "classDef ctxWarn fill:#fef5e0,stroke:#d97706,color:#78350f",
              "classDef ctxSuccess fill:#e6f9ed,stroke:#16a34a,color:#14532d",
              "classDef ctxDanger fill:#fdeaea,stroke:#dc2626,color:#7f1d1d",
              "classDef ctxTeal fill:#e4f7fa,stroke:#0891b2,color:#164e63",
            ];
        code = `${code}\n${palette.join("\n")}\n${nodeClasses.join("\n")}`;
      }
    }

    return code;
  }

  async function waitForMermaid(timeoutMs = 3000) {
    if (typeof window.mermaid !== "undefined") return window.mermaid;
    const start = Date.now();
    while (Date.now() - start < timeoutMs) {
      await new Promise((r) => setTimeout(r, 80));
      if (typeof window.mermaid !== "undefined") return window.mermaid;
    }
    return null;
  }

  async function renderSingleMermaidCard(card, idx, mmd, isDark, gen) {
    if (gen !== mermaidRenderGen || !card.isConnected) return;
    if (card.dataset.mmdTheme === (isDark ? "dark" : "light") && card.dataset.mmdDone === "1") return;

    const stage = card.querySelector(".mermaid-stage");
    const srcEl = card.querySelector(".mermaid-source");
    if (!stage) return;

    const rawCode = card.dataset.mermaidCode || (srcEl ? srcEl.textContent : "") || "";
    card.dataset.mermaidCode = rawCode;
    const wikiCode = normalizeMermaidForWiki(rawCode, isDark);

    if (mmd && wikiCode) {
      const rawStripped = rawCode.replace(/^\s*%%\{[\s\S]*?\}%%\s*/gm, "").trim();
      const candidates = wikiCode === rawStripped ? [wikiCode] : [wikiCode, rawStripped];
      let rendered = false;

      for (let cIdx = 0; cIdx < candidates.length; cIdx++) {
        if (gen !== mermaidRenderGen) return;
        const candidate = candidates[cIdx];
        const renderId = `mmd-${gen}-${idx}-${cIdx}`;
        try {
          // Skip redundant mmd.parse() — mmd.render() parses internally, halving CPU cost per diagram.
          const { svg } = await mmd.render(renderId, candidate);
          if (gen !== mermaidRenderGen) return;
          stage.innerHTML = svg;
          const svgEl = stage.querySelector("svg");
          if (svgEl) {
            const vb = svgEl.viewBox && svgEl.viewBox.baseVal;
            if (vb && vb.width > 0) {
              svgEl.style.width = `${Math.round(vb.width)}px`;
            }
            svgEl.style.maxWidth = "100%";
            svgEl.style.height = "auto";
          }
          rendered = true;
          card.dataset.mmdDone = "1";
          card.dataset.mmdTheme = isDark ? "dark" : "light";
          break;
        } catch (_) {
          // Clean up any orphaned Mermaid error container in document.body
          document.getElementById(`d${renderId}`)?.remove();
          document.getElementById(renderId)?.remove();
        }
      }
      if (!rendered && gen === mermaidRenderGen) {
        stage.innerHTML = `<pre class="mermaid-source">${escapeHtml(rawCode)}</pre>`;
        card.dataset.mmdDone = "1";
        card.dataset.mmdTheme = isDark ? "dark" : "light";
      }
    }

    bindMermaidCardControls(card);
  }

  async function renderMermaidDiagrams() {
    const gen = ++mermaidRenderGen;
    if (mermaidObserver) {
      mermaidObserver.disconnect();
      mermaidObserver = null;
    }

    const cards = Array.from(articleContainer.querySelectorAll(".mermaid-card"));
    if (!cards.length) return;

    const mmd = await waitForMermaid();
    if (gen !== mermaidRenderGen) return;
    const isDark = getEffectiveTheme() === "dark";

    if (mmd) {
      mmd.initialize({
        startOnLoad: false,
        suppressErrorRendering: true,
        theme: "base",
        securityLevel: "loose",
        flowchart: {
          useMaxWidth: true,
          htmlLabels: true,
          curve: "basis",
          padding: 14,
          nodeSpacing: 36,
          rankSpacing: 40,
        },
        themeVariables: isDark
          ? {
              darkMode: true,
              background: "#12192b",
              primaryColor: "#1a2338",
              primaryTextColor: "#e2e8f0",
              primaryBorderColor: "#60a5fa",
              clusterBkg: "#0b1020",
              clusterBorder: "#2f3f5e",
              titleColor: "#f8fafc",
              lineColor: "#94a3b8",
              edgeLabelBackground: "#12192b",
              secondaryColor: "#24304b",
              tertiaryColor: "#1a2338",
              fontFamily: "Inter, -apple-system, sans-serif",
              fontSize: "14px",
            }
          : {
              darkMode: false,
              background: "#ffffff",
              primaryColor: "#eef4ff",
              primaryTextColor: "#1e293b",
              primaryBorderColor: "#2563eb",
              clusterBkg: "#f4f7fd",
              clusterBorder: "#d5e0f2",
              titleColor: "#0f172a",
              lineColor: "#475569",
              edgeLabelBackground: "#ffffff",
              secondaryColor: "#f4f7fd",
              tertiaryColor: "#eef2f9",
              fontFamily: "Inter, -apple-system, sans-serif",
              fontSize: "14px",
            },
      });
    }

    // Bind controls immediately and reset theme marker so lazy re-renders pick up theme changes
    const indexByCard = new Map();
    cards.forEach((card, i) => {
      indexByCard.set(card, i);
      card.dataset.mmdDone = "0";
      bindMermaidCardControls(card);
    });

    // Queue diagrams one at a time with main-thread yields so giant DSA pages never hang the tab
    const renderQueue = [];
    let draining = false;
    const drainQueue = async () => {
      if (draining) return;
      draining = true;
      while (renderQueue.length && gen === mermaidRenderGen) {
        const nextCard = renderQueue.shift();
        if (nextCard.dataset.mmdDone === "1") continue;
        await renderSingleMermaidCard(nextCard, indexByCard.get(nextCard) || 0, mmd, isDark, gen);
        // Yield to browser paint/input between diagrams
        await new Promise((resolve) => setTimeout(resolve, 0));
      }
      draining = false;
    };

    const enqueue = (card) => {
      if (card.dataset.mmdDone === "1" || renderQueue.includes(card)) return;
      renderQueue.push(card);
      drainQueue();
    };

    if ("IntersectionObserver" in window) {
      mermaidObserver = new IntersectionObserver(
        (entries) => {
          if (gen !== mermaidRenderGen) return;
          for (const entry of entries) {
            if (entry.isIntersecting) {
              mermaidObserver.unobserve(entry.target);
              enqueue(entry.target);
            }
          }
        },
        { rootMargin: "600px 0px" }
      );
      for (const card of cards) {
        mermaidObserver.observe(card);
      }
    } else {
      for (const card of cards) {
        enqueue(card);
      }
    }
  }

  function bindMermaidCardControls(card) {
    if (card.dataset.bound === "1") return;
    card.dataset.bound = "1";

    const stage = card.querySelector(".mermaid-stage");
    const readout = card.querySelector(".zoom-readout");
    const setZoom = (val) => {
      const z = Math.min(2.5, Math.max(0.5, Math.round(val * 10) / 10));
      card.dataset.zoom = String(z);
      stage.style.transform = `scale(${z})`;
      readout.textContent = `${Math.round(z * 100)}%`;
    };

    card.querySelector(".m-zoom-out").addEventListener("click", () => setZoom(Number(card.dataset.zoom || 1) - 0.1));
    card.querySelector(".m-zoom-in").addEventListener("click", () => setZoom(Number(card.dataset.zoom || 1) + 0.1));
    card.querySelector(".m-fullscreen").addEventListener("click", () => {
      modalZoom = 1;
      mermaidModalZoomLabel.textContent = "100%";
      mermaidModalCanvas.innerHTML = `<div class="mermaid-stage" style="transform:scale(1)">${stage.innerHTML}</div>`;
      mermaidDialog.showModal();
    });
  }

  // =========================================================================
  // Jupyter Notebook (.ipynb) + Pyodide WebAssembly Python 3.12 Runner
  // =========================================================================

  function renderNotebookPage(data) {
    const nb = data.content || { cells: [] };
    const cells = Array.isArray(nb.cells) ? nb.cells : [];

    const wrapper = document.createElement("div");
    wrapper.className = "prose";

    const toolbar = document.createElement("div");
    toolbar.className = "notebook-toolbar";
    toolbar.innerHTML = `
      <div class="notebook-status" id="nb-pyodide-status">
        <span>🐍 Interactive Python 3.12 Notebook (Pyodide WebAssembly)</span>
      </div>
      <button type="button" class="btn-primary-flat" id="nb-run-all-btn">▶ Run All</button>
    `;
    wrapper.appendChild(toolbar);

    const cellControllers = [];

    cells.forEach((cell, idx) => {
      const sourceText = Array.isArray(cell.source) ? cell.source.join("") : String(cell.source || "");
      if (cell.cell_type === "markdown") {
        const mdDiv = document.createElement("div");
        mdDiv.innerHTML = renderMarkdown(sourceText, data.path);
        groupAdjacentLanguageTabs(mdDiv);
        wrapper.appendChild(mdDiv);
      } else if (cell.cell_type === "code") {
        const cellEl = document.createElement("div");
        cellEl.className = "nb-cell";

        const header = document.createElement("div");
        header.className = "nb-cell-header";
        header.innerHTML = `
          <span class="nb-cell-label">In [${idx + 1}] · Python</span>
          <div class="nb-cell-actions">
            <button type="button" class="tool-btn nb-edit-btn">✎ Edit</button>
            <button type="button" class="btn-primary-flat nb-run-btn">▶ Run Cell</button>
          </div>
        `;

        const viewPre = document.createElement("pre");
        viewPre.innerHTML = `<code>${renderCodeLinesHtml(sourceText, "python")}</code>`;

        const editor = document.createElement("textarea");
        editor.className = "nb-editor";
        editor.value = sourceText;
        editor.hidden = true;
        editor.spellcheck = false;

        const outWrap = document.createElement("div");
        outWrap.className = "nb-output-wrap";
        outWrap.hidden = true;

        cellEl.appendChild(header);
        cellEl.appendChild(viewPre);
        cellEl.appendChild(editor);
        cellEl.appendChild(outWrap);
        wrapper.appendChild(cellEl);

        let isEditing = false;
        const editBtn = header.querySelector(".nb-edit-btn");
        const runBtn = header.querySelector(".nb-run-btn");

        editBtn.addEventListener("click", () => {
          isEditing = !isEditing;
          editor.hidden = !isEditing;
          viewPre.hidden = isEditing;
          editBtn.textContent = isEditing ? "✓ Done" : "✎ Edit";
          if (!isEditing) {
            viewPre.innerHTML = `<code>${renderCodeLinesHtml(editor.value, "python")}</code>`;
          } else {
            editor.focus();
          }
        });

        const runCell = async () => {
          const code = editor.value;
          runBtn.disabled = true;
          runBtn.textContent = "Running…";
          const res = await executePythonInPyodide(code);
          runBtn.disabled = false;
          runBtn.textContent = "▶ Run Cell";

          outWrap.hidden = false;
          if (res.error) {
            outWrap.innerHTML = `
              <span class="nb-output-badge is-error">OUTPUT · ERROR</span>
              <pre class="nb-output-pre is-error">${escapeHtml(res.output ? res.output + "\n" + res.error : res.error)}</pre>
            `;
          } else {
            outWrap.innerHTML = `
              <span class="nb-output-badge">OUTPUT</span>
              <pre class="nb-output-pre">${escapeHtml(res.output || "(no output)")}</pre>
            `;
          }
        };

        runBtn.addEventListener("click", runCell);
        cellControllers.push(runCell);
      }
    });

    articleContainer.innerHTML = "";
    articleContainer.appendChild(wrapper);

    const runAllBtn = document.getElementById("nb-run-all-btn");
    if (runAllBtn) {
      runAllBtn.addEventListener("click", async () => {
        runAllBtn.disabled = true;
        runAllBtn.textContent = "Running All…";
        for (const fn of cellControllers) {
          await fn();
        }
        runAllBtn.disabled = false;
        runAllBtn.textContent = "▶ Run All";
      });
    }
  }

  async function ensurePyodide() {
    if (pyodideInstance) return pyodideInstance;
    if (pyodideLoadingPromise) return pyodideLoadingPromise;

    const statusEl = document.getElementById("nb-pyodide-status");
    if (statusEl) statusEl.textContent = "⏳ Loading Python 3.12 (Pyodide WebAssembly)…";

    pyodideLoadingPromise = new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = PYODIDE_CDN;
      script.onload = async () => {
        try {
          const py = await window.loadPyodide();
          pyodideInstance = py;
          if (statusEl) statusEl.textContent = "✅ Python 3.12 (Pyodide) Ready";
          resolve(py);
        } catch (err) {
          reject(err);
        }
      };
      script.onerror = () => reject(new Error("Could not load Pyodide from CDN. Check your internet connection."));
      document.head.appendChild(script);
    });

    return pyodideLoadingPromise;
  }

  async function executePythonInPyodide(code, stdinText = "") {
    try {
      const py = await ensurePyodide();
      py.globals.set("__user_code__", code);
      py.globals.set("__user_stdin__", stdinText);
      const resultJson = await py.runPythonAsync(`
import io, sys, contextlib, traceback, json
_buf = io.StringIO()
_old_stdin = sys.stdin
sys.stdin = io.StringIO(__user_stdin__)
_err = ""
try:
    with contextlib.redirect_stdout(_buf), contextlib.redirect_stderr(_buf):
        exec(compile(__user_code__, "<snippet>", "exec"), globals())
except Exception:
    _err = traceback.format_exc()
finally:
    sys.stdin = _old_stdin
json.dumps({"output": _buf.getvalue(), "error": _err})
`);
      return JSON.parse(resultJson);
    } catch (err) {
      return { output: "", error: String(err) };
    }
  }

  // =========================================================================
  // On This Page TOC & Scroll-Spy
  // =========================================================================

  function buildToc(headings) {
    const filtered = headings.filter((h) => h.level === 2 || h.level === 3);
    tocHeadings = filtered;

    if (!filtered.length) {
      tocRail.style.display = "none";
      tocNav.innerHTML = "";
      return;
    }

    tocRail.style.display = "";
    tocNav.innerHTML = filtered
      .map(
        (h) =>
          `<a href="#/page/${encodeURIComponent(currentPageId)}#${encodeURIComponent(h.id)}" class="toc-link level-${h.level}" data-target-id="${escapeHtml(h.id)}" title="${escapeHtml(h.text)}">${escapeHtml(h.text)}</a>`
      )
      .join("");

    tocNav.querySelectorAll(".toc-link").forEach((link) => {
      link.addEventListener("click", (e) => {
        e.preventDefault();
        scrollToAnchor(link.dataset.targetId);
        if (window.innerWidth <= 1024) {
          appShell.classList.add("toc-collapsed");
          if (tocToggleBtn) tocToggleBtn.setAttribute("aria-expanded", "false");
          if (appShell.classList.contains("sidebar-collapsed")) sidebarBackdrop.hidden = true;
        }
      });
    });

    updateScrollSpy();
  }

  function scrollToAnchor(id) {
    if (!id) return;
    let el = document.getElementById(id);
    if (!el) {
      const norm = id.toLowerCase().replace(/[^a-z0-9]+/g, "");
      for (const h of articleContainer.querySelectorAll("h1, h2, h3, h4, h5, h6")) {
        const hNorm = (h.id || "").toLowerCase().replace(/[^a-z0-9]+/g, "");
        if (hNorm === norm || hNorm.endsWith(norm) || hNorm.includes(norm)) {
          el = h;
          break;
        }
      }
    }
    if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function updateScrollSpy() {
    if (!tocHeadings.length) return;
    let activeId = tocHeadings[0].id;
    const offset = 110;
    for (const h of tocHeadings) {
      const el = document.getElementById(h.id);
      if (el && el.getBoundingClientRect().top <= offset) {
        activeId = h.id;
      }
    }
    tocNav.querySelectorAll(".toc-link").forEach((a) => {
      a.classList.toggle("active", a.dataset.targetId === activeId);
    });
  }

  // =========================================================================
  // Full-Text Search (Ctrl+K / /)
  // =========================================================================

  function openSearch() {
    if (!searchDialog.open) searchDialog.showModal();
    searchInput.focus();
    searchInput.select();
    runSearch(searchInput.value);
  }

  function runSearch(query) {
    const q = query.trim().toLowerCase();
    if (!q) {
      searchMatches = INDEX.searchIndex.slice(0, 15);
      searchMeta.textContent = `Showing top ${searchMatches.length} of ${INDEX.totalPages} pages`;
    } else {
      const terms = q.split(/\s+/).filter(Boolean);
      const scored = [];
      for (const item of INDEX.searchIndex) {
        const hayTitle = item.title.toLowerCase();
        const hayPath = item.path.toLowerCase();
        const hayHeads = (item.headings || []).join(" ").toLowerCase();
        const hayText = (item.text || "").toLowerCase();

        let score = 0;
        let matched = true;
        for (const t of terms) {
          if (hayTitle.includes(t)) score += 10;
          else if (hayHeads.includes(t)) score += 6;
          else if (hayPath.includes(t)) score += 4;
          else if (hayText.includes(t)) score += 2;
          else {
            matched = false;
            break;
          }
        }
        if (matched) scored.push({ item, score });
      }
      scored.sort((a, b) => b.score - a.score);
      searchMatches = scored.slice(0, 30).map((s) => s.item);
      searchMeta.textContent = `${scored.length} result${scored.length === 1 ? "" : "s"} for "${query.trim()}"`;
    }

    searchSelectedIndex = 0;
    renderSearchResults(q);
  }

  function renderSearchResults(query) {
    if (!searchMatches.length) {
      searchResultsEl.innerHTML = `<div class="search-meta">No matching pages found.</div>`;
      return;
    }

    const firstTerm = query.split(/\s+/).filter(Boolean)[0] || "";
    searchResultsEl.innerHTML = searchMatches
      .map((item, idx) => {
        const snippet = buildSnippet(item.text || "", firstTerm);
        return `
          <button type="button" class="search-result-item${idx === searchSelectedIndex ? " is-selected" : ""}" data-page-id="${escapeHtml(item.id)}" role="option">
            <div class="search-res-title">${escapeHtml(item.title)}</div>
            <div class="search-res-path">${escapeHtml(item.path)}</div>
            <div class="search-res-snippet">${snippet}</div>
          </button>
        `;
      })
      .join("");

    searchResultsEl.querySelectorAll(".search-result-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        searchDialog.close();
        window.location.hash = `#/page/${encodeURIComponent(btn.dataset.pageId)}`;
      });
    });
  }

  function buildSnippet(text, term) {
    if (!text) return "";
    if (!term) return escapeHtml(text.slice(0, 140)) + (text.length > 140 ? "…" : "");
    const lower = text.toLowerCase();
    const pos = lower.indexOf(term.toLowerCase());
    if (pos === -1) return escapeHtml(text.slice(0, 140)) + "…";
    const start = Math.max(0, pos - 50);
    const end = Math.min(text.length, pos + 110);
    const rawSlice = (start > 0 ? "…" : "") + text.slice(start, end) + (end < text.length ? "…" : "");
    const escaped = escapeHtml(rawSlice);
    const re = new RegExp(`(${escapeRegex(escapeHtml(term))})`, "ig");
    return escaped.replace(re, "<mark>$1</mark>");
  }

  // =========================================================================
  // Event Listeners & Helpers
  // =========================================================================

  function setSidebarCollapsed(collapsed) {
    appShell.classList.toggle("sidebar-collapsed", collapsed);
    sidebarToggle.setAttribute("aria-expanded", String(!collapsed));
    if (window.innerWidth <= 860 && !collapsed) {
      appShell.classList.add("toc-collapsed");
      if (tocToggleBtn) tocToggleBtn.setAttribute("aria-expanded", "false");
    }
    const tocOpenMobile = window.innerWidth <= 1024 && !appShell.classList.contains("toc-collapsed");
    if (window.innerWidth <= 860) {
      sidebarBackdrop.hidden = collapsed && !tocOpenMobile;
    } else {
      sidebarBackdrop.hidden = !tocOpenMobile;
    }
  }

  function setupEventListeners() {
    if (trackTabsEl) {
      trackTabsEl.querySelectorAll(".track-tab").forEach((btn) => {
        btn.addEventListener("click", () => {
          setActiveTrack(btn.dataset.track, true);
        });
      });
    }

    articleContainer.addEventListener("click", (e) => {
      const link = e.target.closest("a[href]");
      if (!link) return;
      const href = link.getAttribute("href") || "";
      if (!href.startsWith("#")) return;

      if (href === "#" || href === "#/") {
        e.preventDefault();
        window.scrollTo({ top: 0, behavior: "smooth" });
        return;
      }

      const pageAnchorMatch = href.match(/^#\/page\/([^#]+)#(.+)$/);
      if (pageAnchorMatch && decodeURIComponent(pageAnchorMatch[1]) === currentPageId) {
        e.preventDefault();
        const targetAnchor = decodeURIComponent(pageAnchorMatch[2]);
        if (window.location.hash !== href) history.pushState(null, "", href);
        scrollToAnchor(targetAnchor);
        return;
      }

      if (!href.startsWith("#/")) {
        e.preventDefault();
        const targetAnchor = decodeURIComponent(href.slice(1));
        const nextHash = `#/page/${encodeURIComponent(currentPageId)}#${encodeURIComponent(targetAnchor)}`;
        if (window.location.hash !== nextHash) history.pushState(null, "", nextHash);
        scrollToAnchor(targetAnchor);
      }
    });

    sidebarToggle.addEventListener("click", () => {
      setSidebarCollapsed(!appShell.classList.contains("sidebar-collapsed"));
    });
    if (sidebarCollapseBtn) {
      sidebarCollapseBtn.addEventListener("click", () => setSidebarCollapsed(true));
    }
    if (sidebarExpandBtn) {
      sidebarExpandBtn.addEventListener("click", () => setSidebarCollapsed(false));
    }

    const setTocCollapsed = (collapsed) => {
      appShell.classList.toggle("toc-collapsed", collapsed);
      if (tocToggleBtn) tocToggleBtn.setAttribute("aria-expanded", String(!collapsed));
      if (window.innerWidth <= 1024) {
        if (!collapsed && window.innerWidth <= 860) {
          appShell.classList.add("sidebar-collapsed");
          sidebarToggle.setAttribute("aria-expanded", "false");
        }
        const leftOpen = window.innerWidth <= 860 && !appShell.classList.contains("sidebar-collapsed");
        sidebarBackdrop.hidden = collapsed && !leftOpen;
      }
    };

    if (tocToggleBtn) {
      tocToggleBtn.addEventListener("click", () => {
        setTocCollapsed(!appShell.classList.contains("toc-collapsed"));
      });
    }
    if (tocCollapseBtn) {
      tocCollapseBtn.addEventListener("click", () => setTocCollapsed(true));
    }
    if (tocExpandBtn) {
      tocExpandBtn.addEventListener("click", () => setTocCollapsed(false));
    }

    sidebarBackdrop.addEventListener("click", () => {
      setSidebarCollapsed(true);
      if (window.innerWidth <= 1024) {
        appShell.classList.add("toc-collapsed");
        if (tocToggleBtn) tocToggleBtn.setAttribute("aria-expanded", "false");
        sidebarBackdrop.hidden = true;
      }
    });

    themeToggleBtn.addEventListener("click", toggleTheme);

    markReadBtn.addEventListener("click", () => {
      if (!currentPageId) return;
      if (readPages.has(currentPageId)) readPages.delete(currentPageId);
      else readPages.add(currentPageId);
      saveReadPages();
      updateProgressUI();
    });

    pagerPrev.addEventListener("click", () => {
      if (pagerPrev.dataset.targetId) {
        window.location.hash = `#/page/${encodeURIComponent(pagerPrev.dataset.targetId)}`;
      }
    });

    pagerNext.addEventListener("click", () => {
      if (pagerNext.dataset.targetId) {
        window.location.hash = `#/page/${encodeURIComponent(pagerNext.dataset.targetId)}`;
      }
    });

    const scrollTopFn = () => window.scrollTo({ top: 0, behavior: "smooth" });
    pagerTop.addEventListener("click", scrollTopFn);
    floatingTopBtn.addEventListener("click", scrollTopFn);

    window.addEventListener("scroll", () => {
      floatingTopBtn.hidden = window.scrollY < 320;
      updateScrollSpy();
    }, { passive: true });

    // Search triggers
    searchTrigger.addEventListener("click", openSearch);
    searchCloseBtn.addEventListener("click", () => searchDialog.close());
    searchInput.addEventListener("input", () => runSearch(searchInput.value));

    searchInput.addEventListener("keydown", (e) => {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        if (searchMatches.length) {
          searchSelectedIndex = (searchSelectedIndex + 1) % searchMatches.length;
          renderSearchResults(searchInput.value.trim().toLowerCase());
        }
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        if (searchMatches.length) {
          searchSelectedIndex = (searchSelectedIndex - 1 + searchMatches.length) % searchMatches.length;
          renderSearchResults(searchInput.value.trim().toLowerCase());
        }
      } else if (e.key === "Enter" && searchMatches[searchSelectedIndex]) {
        e.preventDefault();
        searchDialog.close();
        window.location.hash = `#/page/${encodeURIComponent(searchMatches[searchSelectedIndex].id)}`;
      }
    });

    // Global keyboard shortcuts: Ctrl+K / Cmd+K / '/'
    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        openSearch();
        return;
      }
      if (
        e.key === "/" &&
        !searchDialog.open &&
        !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName || "")
      ) {
        e.preventDefault();
        openSearch();
      }
    });

    // Mermaid fullscreen controls
    mermaidModalClose.addEventListener("click", () => mermaidDialog.close());
    const setModalZoom = (z) => {
      modalZoom = Math.min(3, Math.max(0.4, Math.round(z * 10) / 10));
      mermaidModalZoomLabel.textContent = `${Math.round(modalZoom * 100)}%`;
      const st = mermaidModalCanvas.querySelector(".mermaid-stage");
      if (st) st.style.transform = `scale(${modalZoom})`;
    };
    mermaidModalZoomIn.addEventListener("click", () => setModalZoom(modalZoom + 0.15));
    mermaidModalZoomOut.addEventListener("click", () => setModalZoom(modalZoom - 0.15));
    mermaidModalZoomReset.addEventListener("click", () => setModalZoom(1));
  }

  function setupDialogOutsideClickFallback() {
    if ("closedBy" in HTMLDialogElement.prototype) return;
    const isOutside = (e, dlg) => {
      const r = dlg.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    for (const dlg of document.querySelectorAll('dialog[closedby="any"]')) {
      let downOutside = false;
      dlg.addEventListener("pointerdown", (e) => { downOutside = isOutside(e, dlg); });
      dlg.addEventListener("pointerup", (e) => { if (downOutside && isOutside(e, dlg)) dlg.close(); });
    }
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function escapeRegex(str) {
    return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }

  init();
})();
