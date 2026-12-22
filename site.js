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

  /* ---- home: the masthead is clear over the steel and solid below it ---- */
  var head = document.querySelector(".at-home .masthead");
  if (head) {
    var solid = function () { head.classList.toggle("solid", window.scrollY > window.innerHeight * 0.55); };
    window.addEventListener("scroll", solid, { passive: true });
    solid();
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
