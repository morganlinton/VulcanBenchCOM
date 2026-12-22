/* VulcanBench Frontier v4 board: one chart, score against cost (or tokens, or minutes), highlight efficient effort levels. */
(function () {
  "use strict";
  var app = document.getElementById("v4app");
  if (!app || !window.VB_V4) return;
  var DATA = window.VB_V4, COLS = DATA.columns, COLORS = DATA.colors, EFFORTS = DATA.efforts;
  var LABEL = { low: "Low", medium: "Medium", high: "High", "extra-high": "Extra High", max: "Max", "default": "Default" };
  var MODELS = [];
  COLS.forEach(function (c) { if (!MODELS.some(function (m) { return m.key === c.key; })) MODELS.push({ key: c.key, name: c.model, harness: c.harness }); });
  var AXES = {
    usd: { label: "Average cost per task (API-equivalent, list rates)", fmt: function (v) { return v === 0 ? "$0" : "$" + (v < 1 ? v.toFixed(2) : Number.isInteger(v) ? v : v.toFixed(1)); }, tip: function (r) { return "$" + r.usd.toFixed(2) + " per task"; } },
    output_tokens_median: { label: "Median completion tokens per task (reasoning included)", fmt: fmtTokens, tip: function (r) { return fmtTokens(r.output_tokens_median) + " tokens per task"; } },
    minutes: { label: "Minutes per task", fmt: function (v) { return String(v); }, tip: function (r) { return r.minutes.toFixed(1) + " min per task"; } }
  };
  function plotted() { return COLS.filter(function (r) { return r[xKey] !== null && r[xKey] !== undefined; }); }  // unpriced columns sit out the cost view
  var MISSING = { usd: "No list price", output_tokens_median: "No token count", minutes: "No time" };  // why a column sits out a view
  var VIEW = { usd: "Cost", output_tokens_median: "Tokens", minutes: "Minutes" };
  function sitsOut() {
    // Models off this view, grouped by the views they do appear on, as caption text.
    var groups = {}, order = [];
    unplotted().forEach(function (m) {
      var rows = COLS.filter(function (r) { return r.key === m.key; });
      var on = ["usd", "output_tokens_median", "minutes"].filter(function (k) { return rows.some(function (r) { return r[k] !== null && r[k] !== undefined; }); });
      var key = on.join(",");
      if (!groups[key]) { groups[key] = { on: on, ms: [] }; order.push(key); }
      groups[key].ms.push(m);
    });
    return order.map(function (key) {
      var g = groups[key], many = g.ms.length > 1, views = g.on.map(function (k) { return VIEW[k]; });
      return " " + names(g.ms) + (many ? " have " : " has ") + MISSING[xKey].toLowerCase() + ", so " + (many ? "they are" : "it is") +
        " on the " + (views.length > 1 ? views.slice(0, -1).join(", ") + " and " + views[views.length - 1] + " views" : views[0] + " view") + " only.";
    }).join("");
  }
  function unplotted() { return MODELS.filter(function (m) { return !plotted().some(function (r) { return r.key === m.key; }); }); }
  var SHORT_EFFORT = { low: "Low", medium: "Med", high: "High", "extra-high": "XHigh", max: "Max", "default": "Default" };
  var xKey = "usd";
  try { var saved = localStorage.getItem("vb_v4_axis"); if (saved && AXES[saved]) xKey = saved; } catch (e) {}

  function fmtTokens(v) { return v >= 1e6 ? (v / 1e6).toFixed(1) + "M" : v >= 1e3 ? Math.round(v / 1e3) + "k" : String(Math.round(v)); }
  function median(v) { var a = v.slice().sort(function (p, q) { return p - q; }), h = a.length >> 1; return a.length % 2 ? a[h] : (a[h - 1] + a[h]) / 2; }
  var QUAD = { usd: "cost", output_tokens_median: "token count", minutes: "time" };  // what the shaded corner is cheaper in, per x axis
  function names(ms) { return ms.map(function (m) { return m.name; }).join(" and "); }
  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  var zoom = "all", ZOOM_MIN = 80;  // "top" keeps the y axis to 80 and up, where most levels crowd together
  try { var z = localStorage.getItem("vb_v4_zoom"); if (z === "top") zoom = z; } catch (e) {}
  var pinned = {}, hoverKey = null;

  function ymin() { return zoom === "top" ? ZOOM_MIN : Math.max(0, Math.floor(Math.min.apply(null, plotted().map(function (r) { return r.combined; })) / 10) * 10); }
  function shown() { var lo = ymin(); return plotted().filter(function (r) { return r.combined >= lo; }); }  // levels inside the y range
  function hidden() { var s = shown(); return MODELS.filter(function (m) { return plotted().some(function (r) { return r.key === m.key; }) && !s.some(function (r) { return r.key === m.key; }); }); }

  // A level is efficient if none scores higher for the same spend or at least as well for less.
  function frontier(rows) {
    return rows.filter(r => !rows.some(q => q[xKey] <= r[xKey] && q.combined >= r.combined &&
      (q[xKey] < r[xKey] || q.combined > r.combined))).sort((a, b) => a[xKey] - b[xKey]);
  }

  function chart() {
    const wrap = app.querySelector(".v4plotwrap");
    const width = wrap.clientWidth, compact = width < 560;
    const height = compact ? 350 : 428;
    const left = compact ? 29 : 38, right = width - 18, top = 18, bottom = height - 32;
    const rows = shown(), edge = frontier(rows), lo = ymin();
    const hi = Math.ceil((Math.max(...rows.map(r => r.combined)) + 2) / 2) * 2;
    const share = lo >= ZOOM_MIN ? 1 : 0.71;
    const cut = top + (bottom - top) * share;
    const y = score => score >= ZOOM_MIN ? top + (hi - score) * (cut - top) / (hi - ZOOM_MIN)
      : cut + (ZOOM_MIN - score) * (bottom - cut) / (ZOOM_MIN - lo);
    const values = rows.map(r => r[xKey]);
    const min = Math.min(...values), max = Math.max(...values);
    // The positive measurements span several orders of magnitude. Allow zero in future data.
    const scale = min > 0 ? Math.log : v => Math.log1p(v);
    const x = v => left + 9 + (scale(v) - scale(min)) / (scale(max) - scale(min)) * (right - left - 18);
    const axis = AXES[xKey];
    const ticks = [];
    if (min === 0) ticks.push(0);
    for (let n = -2; n < 8; n++) {
      for (const u of [1, 2, 5]) {
        const v = u * Math.pow(10, n);
        if (v >= min && v <= max && (!ticks.length || x(v) - x(ticks.at(-1)) >= (compact ? 46 : 52))) ticks.push(v);
      }
    }
    const levels = [];
    for (let i = lo; i <= hi; i += i < ZOOM_MIN ? 10 : zoom === "top" ? 2 : 4) levels.push(i);
    const medianX = x(median(plotted().map(r => r[xKey])));
    let svg = '<rect class="v4zone" x="' + left + '" y="' + top + '" width="' + (medianX - left) +
      '" height="' + (cut - top) + '" fill="#fff6f1"><title>Most attractive quadrant</title></rect>';
    for (const v of ticks) {
      svg += `<path class="grid" d="M${x(v)} ${top}V${bottom}"/><text x="${x(v)}" y="${bottom+22}">${axis.fmt(v)}</text>`;
    }
    for (const v of levels) {
      svg += `<path class="grid" d="M${left} ${y(v)}H${right}"/><text text-anchor="end" x="${left-10}" y="${y(v)+4}">${v}</text>`;
    }
    if (lo < ZOOM_MIN) svg += `<path d="M${left-4} ${cut+11}l8 -4m-8 8l8 -4" stroke="#85898d"/>`;
    const xy = r => x(r[xKey]) + "," + y(r.combined);
    svg += `<polyline class="v4edge" points="${edge.map(xy).join(" ")}"/>`;

    // Keep labels clear of both other labels and the measured points.
    const boxes = rows.map(r => [x(r[xKey])-6, y(r.combined)-6, 12, 12]);
    const labels = (list, name, occupied) => {
      let out = "";
      for (const r of list) {
        const cx = x(r[xKey]), cy = y(r.combined), text = name(r);
        const w = text.length * (compact ? 6.5 : 7.2) + 6;
        for (const [dx, dy] of [[-w/2,-29],[10,-24],[-w-10,-24],[10,-9],[-w-10,-9],[-w/2,10],[10,8],[-w-10,8]]) {
          const a = cx + dx, b = cy + dy;
          if (a < left || a + w > width || b < 0 || b+18 > bottom) continue;
          if (occupied.some(([l,t,ww,hh]) => a < l+ww && a+w > l && b < t+hh && b+18 > t)) continue;
          occupied.push([a,b,w,18]);
          out += `<text class="v4name" x="${a+w/2}" y="${b+13}">${esc(text)}</text>`;
          break;
        }
      }
      return out;
    };
    const point = r => `<circle class="v4point${edge.includes(r) ? " efficient" : ""}" cx="${x(r[xKey])}" cy="${y(r.combined)}" r="${edge.includes(r) ? 5.4 : 4.3}" data-row="${COLS.indexOf(r)}"/>`;
    for (const m of MODELS) {
      const series = rows.filter(r => r.key === m.key).sort((a,b) => EFFORTS.indexOf(a.effort)-EFFORTS.indexOf(b.effort));
      if (!series.length) continue;
      svg += `<g class="v4m" data-m="${m.key}" style="--model:${COLORS[m.key]}">
        <polyline points="${series.map(xy).join(" ")}"/>${series.map(point).join("")}
        <g class="v4eff">${labels(series, r => SHORT_EFFORT[r.effort], [])}</g></g>`;
    }
    const ends = edge.filter((r,i) => !edge.slice(i+1).some(q => q.key === r.key)).reverse();
    const markers = edge.map(r => `<circle cx="${x(r[xKey])}" cy="${y(r.combined)}" r="5.4" fill="var(--orange)" stroke="white" stroke-width="1.5"/>`).join("");
    svg += `<g class="v4auto">${markers}${labels(ends, r => r.model, boxes)}</g>`;
    wrap.innerHTML = `<svg class="v4plot" viewBox="0 0 ${width} ${height}" role="group" tabindex="0"
      aria-label="Score by ${esc(axis.label)}. Use the arrow keys to inspect points and Enter to select a model.">${svg}</svg>
      <div class="v4tip" role="status" hidden></div>`;
    focus();
  }

  function tipText(r) {
    // Everything the board carries for one level: the chart's x value first, then the other two.
    var rest = ["usd", "minutes", "output_tokens_median"].filter(function (k) { return k !== xKey; }).map(function (k) { return r[k] === null || r[k] === undefined ? MISSING[k] : AXES[k].tip(r); });
    return [r.model + " " + LABEL[r.effort] + r.mark + (r.best ? ", best" : ""), r.combined.toFixed(2) + " score, SE " + r.combined_se.toFixed(2),
      AXES[xKey].tip(r), "Code quality " + r.code_quality.toFixed(2), r.passed + "/" + r.passed_of + " passed"].concat(rest).join("|");
  }

  function legend() {
    const rows = shown();
    const models = MODELS.map(m => ({ ...m, score: Math.max(...rows.filter(r => r.key === m.key).map(r => r.combined)) }));
    return models.sort((a,b) => b.score - a.score).map(m => {
      const off = !Number.isFinite(m.score);
      return `<button type="button" class="v4key" data-m="${m.key}" style="--model:${COLORS[m.key]}" aria-pressed="false" ${off ? "disabled" : ""}>
        <span>${esc(m.name)}</span><b>${off ? "N/A" : m.score.toFixed(2)}</b></button>`;
    }).join("");
  }

  function focus() {
    const svg = app.querySelector(".v4plot");
    const active = new Set(Object.keys(pinned));
    if (hoverKey) active.add(hoverKey);
    svg.classList.toggle("focus", active.size > 0);
    svg.querySelectorAll(".v4m").forEach(group => {
      const on = active.has(group.dataset.m);
      group.classList.toggle("on", on);
      if (on) svg.insertBefore(group, svg.querySelector(".v4auto"));
    });
    app.querySelectorAll(".v4key").forEach(key => {
      key.classList.toggle("on", active.has(key.dataset.m));
      key.setAttribute("aria-pressed", String(!!pinned[key.dataset.m]));
    });
    app.querySelector(".v4clear").disabled = !Object.keys(pinned).length;
  }

  function render() {
    const rows = shown(), gone = hidden();
    const budget = { usd: "cost", minutes: "time", output_tokens_median: "token" }[xKey];
    hoverKey = null;
    for (const key of Object.keys(pinned)) if (!rows.some(r => r.key === key)) delete pinned[key];
    const modes = (key, label, choices, active) => `<div class="v4modes" role="group" aria-label="${label}">${choices.map(([k,name]) =>
      `<button type="button" class="${active === k ? "active" : ""}" aria-pressed="${active === k}" data-${key}="${k}">${name}</button>`).join("")}</div>`;
    app.innerHTML = `<figure class="v4chart">
      <div class="v4controls">
        <h2>Pareto frontier</h2>
        ${modes("x", "Compare score against", Object.entries(VIEW), xKey)}
        ${modes("zoom", "Score range", [["all","All scores"],["top","80 and up"]], zoom)}
      </div>
      <div class="v4frame">
        <div class="v4canvas">
          <div class="v4guide"><strong>Score</strong><span>Frontier</span><span>Other results</span></div>
          <div class="v4plotwrap"></div>
          <div class="v4axis">${AXES[xKey].label} · Log scale</div>
        </div>
        <div class="v4side">
          <div class="v4head">Models (${MODELS.length}) <button type="button" class="v4clear" disabled>Clear</button><span>Best score</span></div>
          <div class="v4legend" role="group" aria-label="Highlight models">${legend()}</div>
        </div>
      </div>
      <figcaption>
        <b>Each dot represents one model and effort level.</b> Orange marks the best scores for a given ${budget} budget. Select models to compare effort levels.
        <details><summary>Scale and data coverage</summary>
          <p>Shading marks scores of 80 or higher below the median ${QUAD[xKey]}. Horizontal spacing is logarithmic.${zoom === "all" ? " The score scale expands above 80 to separate close results." : ""}
          ${gone.length ? esc(names(gone)) + (gone.length > 1 ? " have" : " has") + " no level at 80 or above." : ""}
          ${esc(sitsOut())}</p>
        </details>
      </figcaption>
    </figure>`;
    chart();
    try { localStorage.setItem("vb_v4_axis", xKey); localStorage.setItem("vb_v4_zoom", zoom); } catch (e) {}
  }

  let current = null;
  function inspect(point) {
    if (current) current.classList.remove("inspected");
    current = point;
    const box = app.querySelector(".v4tip");
    box.hidden = !point;
    if (!point) return;
    const r = COLS[point.dataset.row];
    point.classList.add("inspected");
    box.innerHTML = tipText(r).split("|").map((v,i) => i ? "<span>" + esc(v) + "</span>" : "<b>" + esc(v) + "</b>").join("");
    const a = box.parentElement.getBoundingClientRect(), d = point.getBoundingClientRect();
    const x = d.left - a.left + d.width/2, y = d.top - a.top + d.height/2;
    box.style.left = Math.max(0, Math.min(x - box.offsetWidth/2, a.width - box.offsetWidth)) + "px";
    box.style.top = (y > box.offsetHeight+10 ? y-box.offsetHeight-10 : y+10) + "px";
  }

  function highlight(key) {
    if (hoverKey !== key) { hoverKey = key; focus(); }
  }

  function toggle(key) {
    if (pinned[key]) delete pinned[key];
    else pinned[key] = true;
    hoverKey = null;
    focus();
  }

  // Match the closest measured point even when two hit areas overlap.
  function nearest(e) {
    const svg = e.target.closest(".v4plot");
    if (!svg) return null;
    const rect = svg.getBoundingClientRect();
    let hit = null, distance = e.pointerType === "touch" ? 20 : 12;
    for (const dot of svg.querySelectorAll(".v4point")) {
      const d = Math.hypot(e.clientX-rect.left-dot.cx.baseVal.value, e.clientY-rect.top-dot.cy.baseVal.value);
      if (d < distance) { distance = d; hit = dot; }
    }
    return hit;
  }
  app.addEventListener("click", e => {
    const button = e.target.closest("button");
    if (!button) {
      const point = nearest(e);
      if (point) toggle(COLS[point.dataset.row].key);
      else highlight(null);
      inspect(point);
      return;
    }
    inspect(null);
    const {x, zoom: range, m} = button.dataset;
    if (x || range) {
      if (x) xKey = x;
      if (range) zoom = range;
      render();
      app.querySelector(x ? "[data-x].active" : "[data-zoom].active").focus({preventScroll:true});
    } else if (m) toggle(m);
    else { pinned = {}; hoverKey = null; focus(); }
  });
  app.addEventListener("pointermove", e => {
    if (e.pointerType === "touch") return;
    const key = e.target.closest(".v4key:enabled");
    const point = nearest(e);
    highlight(key ? key.dataset.m : point ? COLS[point.dataset.row].key : null);
    if (point !== current) inspect(point);
  });
  app.addEventListener("pointerleave", e => {
    if (e.pointerType !== "touch") { highlight(null); inspect(null); }
  });
  app.addEventListener("focusin", e => {
    if (e.target.matches(".v4key")) highlight(e.target.dataset.m);
  });
  app.addEventListener("focusout", () => { highlight(null); inspect(null); });
  app.addEventListener("keydown", e => {
    if (!e.target.matches(".v4plot")) return;
    if (e.key === "Escape") { inspect(null); highlight(null); return; }
    if (e.key === "Enter" && current) { toggle(COLS[current.dataset.row].key); return; }
    if (!e.key.startsWith("Arrow")) return;
    e.preventDefault();
    const dots = Array.from(e.target.querySelectorAll(".v4point")).sort((a,b) =>
      COLS[a.dataset.row][xKey] - COLS[b.dataset.row][xKey]);
    const i = dots.indexOf(current), step = ["ArrowLeft","ArrowUp"].includes(e.key) ? -1 : 1;
    const next = dots[i < 0 ? 0 : (i + step + dots.length) % dots.length];
    highlight(COLS[next.dataset.row].key);
    inspect(next);
  });
  render();
  let lastWidth = app.clientWidth;
  new ResizeObserver(() => {
    if (app.clientWidth !== lastWidth) {
      lastWidth = app.clientWidth;
      inspect(null);
      chart();
    }
  }).observe(app);
})();
