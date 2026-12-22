/* Shared navigation, search and homepage controls. */
(function () {
  "use strict";

  /* ---- CTA click events (GA4) ---- */
  document.addEventListener("click", function (e) {
    var a = e.target.closest ? e.target.closest("a.btn") : null;
    if (!a || typeof window.gtag !== "function") return;
    window.gtag("event", "cta_click", {
      cta_text: (a.textContent || "").trim(),
      cta_url: a.getAttribute("href") || "",
      page_path: window.location.pathname
    });
  });

  // Each trace viewer works independently. Without scripts all panels stay readable.
  document.querySelectorAll("#trace .views, #analytics .views").forEach(function (views) {
    var buttons = views.querySelectorAll("button");
    function showView(active) {
      buttons.forEach(function (button) {
        button.setAttribute("aria-pressed", String(button === active));
        document.getElementById(button.getAttribute("aria-controls")).hidden = button !== active;
      });
    }
    buttons.forEach(function (button) {
      button.addEventListener("click", function () { showView(button); });
    });
    showView(buttons[0]);
    views.hidden = false;
  });

  // Highlight the actual command text, keeping it intact for selection and copy.
  const commands = document.getElementById("commands");
  if (commands) {
    const parts = commands.textContent.split(/(vulcanbench|--[a-z-]+)/g);
    commands.replaceChildren();
    parts.forEach((part, i) => {
      if (i % 2 === 0) return commands.append(part);
      const token = document.createElement("span");
      token.className = part === "vulcanbench" ? "executable" : "option";
      token.textContent = part;
      commands.append(token);
    });
  }
  var copy = document.querySelector(".terminal .copy");
  if (copy && navigator.clipboard) {
    copy.hidden = false;
    copy.addEventListener("click", async function () {
      try {
        await navigator.clipboard.writeText(commands.textContent);
        copy.textContent = "Copied";
      } catch (error) {
        window.getSelection().selectAllChildren(commands);
        copy.textContent = "Selected for manual copy";
      }
      setTimeout(function () { copy.textContent = "Copy commands"; }, 2500);
    });
  }

  /* ---- phone menu ---- */
  var toggle = document.querySelector(".nav-toggle"), nav = document.getElementById("site-nav");
  if (toggle && nav) {
    var set = function (open) {
      nav.classList.toggle("open", open);
      toggle.setAttribute("aria-expanded", String(open));
      toggle.textContent = open ? "Close" : "Menu";
    };
    toggle.addEventListener("click", function () { set(!nav.classList.contains("open")); });
    document.addEventListener("click", function (e) {
      if (nav.classList.contains("open") && !e.target.closest(".masthead")) set(false);
    });
    matchMedia("(max-width: 960px)").addEventListener("change", () => set(false));
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) { set(false); toggle.focus(); }
    });
  }
})();

// Local search. The only network request is for a static list of destinations.
(function () {
  "use strict";
  const nav = document.querySelector("#site-nav");
  if (!nav || !window.HTMLDialogElement) return;
  const root = new URL(".", document.currentScript.src);
  const trigger = document.createElement("button");
  trigger.type = "button";
  trigger.className = "find-trigger";
  trigger.setAttribute("aria-label", "Search VulcanBench");
  trigger.setAttribute("aria-haspopup", "dialog");
  trigger.setAttribute("aria-keyshortcuts", "Control+k Meta+k");
  trigger.innerHTML = '<span class="magnifier"></span><kbd>' + (/Mac|iPhone|iPad/.test(navigator.platform) ? "⌘ K" : "Ctrl K") + '</kbd>';
  nav.after(trigger);
  const dialog = document.createElement("dialog");
  dialog.className = "finder";
  dialog.setAttribute("aria-label", "Search VulcanBench");
  dialog.innerHTML = `
    <div class="find-bar">
      <span class="magnifier"></span>
      <input type="search" aria-label="Search pages" placeholder="Search models, reports, guides..." autocomplete="off" spellcheck="false" autofocus>
      <button type="button" aria-label="Close search">Esc</button>
    </div>
    <div class="find-status" role="status"></div>
    <div class="find-list"></div>
    <div class="find-help"><kbd>↑</kbd><kbd>↓</kbd> Navigate <kbd>↵</kbd> Open <span>Search stays on this device</span></div>`;
  document.body.append(dialog);
  const field = dialog.querySelector("input");
  const status = dialog.querySelector(".find-status");
  const list = dialog.querySelector(".find-list");
  const normalize = text => text.toLowerCase().replace(/[^a-z0-9]+/g, "");
  let catalog, active;

  function select(index) {
    list.children[active]?.removeAttribute("aria-current");
    active = index;
    const link = list.children[index];
    if (link) {
      link.setAttribute("aria-current", "true");
      link.scrollIntoView({block: "nearest"});
    }
  }

  function render() {
    if (!catalog) return;
    const query = field.value.trim();
    const words = query.split(/\s+/).map(normalize).filter(Boolean);
    const hits = catalog.filter(row => words.length ? words.every(w => row.key.includes(w)) : row.kind === "Shortcut");
    const weight = row => row.name.startsWith(normalize(query)) ? 2 : Number(words.every(w => row.name.includes(w)));
    if (words.length) hits.sort((a,b) => weight(b) - weight(a));
    status.textContent = !words.length ? "Quick links" : hits.length ? hits.length + (hits.length === 1 ? " result" : " results") : "No matches. Try a model or a shorter search.";
    list.replaceChildren();
    for (const row of hits) {
      const link = document.createElement("a");
      link.href = new URL(row.path, root);
      const label = document.createElement("span");
      label.textContent = row.title;
      const kind = document.createElement("small");
      kind.textContent = row.kind;
      link.append(label, kind);
      list.append(link);
    }
    list.scrollTop = 0;
    select(0);
  }

  async function openSearch() {
    if (nav.classList.contains("open")) document.querySelector(".nav-toggle").click();
    field.value = "";
    dialog.showModal();
    field.focus();
    if (!catalog) {
      status.textContent = "Loading pages...";
      try {
        const response = await fetch(new URL("assets/search.json?v=3", root));
        if (!response.ok) throw new Error();
        catalog = (await response.json()).map(row => ({
          ...row, name: normalize(row.title), key: normalize([row.title, row.kind, row.tags, row.path].join(" "))
        }));
      } catch {
        status.textContent = "Search is unavailable. Close and reopen to retry.";
        return;
      }
    }
    render();
  }

  trigger.addEventListener("click", openSearch);
  const activeLink = nav.querySelector(".active");
  if (activeLink) activeLink.setAttribute("aria-current", activeLink.pathname === location.pathname || location.pathname === root.pathname ? "page" : "location");
  dialog.querySelector("button").addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", e => {
    if (e.target === dialog || e.target.closest("a")) dialog.close();
  });
  field.addEventListener("input", render);
  list.addEventListener("focusin", e => select(Array.from(list.children).indexOf(e.target)));
  dialog.addEventListener("keydown", e => {
    if (e.isComposing) return;
    if (e.key === "Escape") {
      e.preventDefault();
      dialog.close();
      return;
    }
    if (!list.children.length) return;
    if (e.key === "Enter" && e.target === field) {
      e.preventDefault();
      list.children[active].click();
    } else if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      const next = (active + (e.key === "ArrowDown" ? 1 : -1) + list.children.length) % list.children.length;
      if (e.target === field) select(next);
      else list.children[next].focus();
    }
  });
  document.addEventListener("keydown", e => {
    if (e.defaultPrevented || e.altKey || e.isComposing) return;
    const shortcut = (e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k";
    const slash = e.key === "/" && !e.metaKey && !e.ctrlKey && !e.target.closest("input, textarea, select, [contenteditable]");
    if (shortcut || slash) {
      e.preventDefault();
      if (!dialog.open) openSearch();
    }
  });
})();

// Give readers a short way home at the end of long pages.
(function () {
  const tag = document.querySelector("footer .tag");
  if (tag) {
    const link = document.createElement("a");
    link.href = new URL("behind-the-mountains.html", document.currentScript.src);
    link.title = "Behind the mountains";
    link.textContent = tag.textContent;
    tag.replaceChildren(link);
  }
  const foot = document.querySelector("footer .fnav");
  if (!foot) return;
  const top = document.createElement("button");
  top.className = "to-top";
  top.type = "button";
  top.textContent = "Back to top";
  top.addEventListener("click", () => {
    document.querySelector(".masthead .brand a").focus({preventScroll: true});
    window.scrollTo(0, 0);
  });
  foot.append(top);
})();
