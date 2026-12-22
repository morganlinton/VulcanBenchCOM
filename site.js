/* VulcanBench: CTA analytics and the phone menu. No dependencies. */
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
  document.querySelectorAll("#trace .views").forEach(function (views) {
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

  var copy = document.querySelector(".terminal .copy");
  if (copy && navigator.clipboard) {
    copy.hidden = false;
    copy.addEventListener("click", async function () {
      var commands = document.getElementById("commands");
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
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) { set(false); toggle.focus(); }
    });
  }
})();
