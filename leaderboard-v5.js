/* VulcanBench Frontier v5 board: renders frontier-v5-board.json (the board script's grid-board.json, published by
   scripts/build_frontier_v5_board.py). The score is environments fully solved (R29, R33), the only measure.
   No speed column and no Code quality panel. */
(function () {
  "use strict";
  var app = document.getElementById("v5app");
  if (!app) return;

  // Display names for the ids in the run records; an unknown id is shown as it is.
  var MODELS = {
    "gpt-6.2-sol": { name: "GPT-6.2 Sol", lab: "OpenAI", page: "models/gpt-6-2-sol.html" },
    "gpt-6.1-terra": { name: "GPT-6.1 Terra", lab: "OpenAI", page: "models/gpt-6-1-terra.html" },
    "claude-fable-5-2": { name: "Claude Fable 5.2", lab: "Anthropic", page: "models/claude-fable-5-2.html" },
    "deepseek-flash": { name: "DeepSeek V4.1 Flash", lab: "DeepSeek", page: "models/deepseek-v4-1-flash.html" },
    "deepseek-v4.1-flash": { name: "DeepSeek V4.1 Flash", lab: "DeepSeek", page: "models/deepseek-v4-1-flash.html" }
  };
  var AGENTS = { codex: "Codex CLI", "claude-code": "Claude Code", dsh: "DeepSeek Harness", "deepseek-harness": "DeepSeek Harness" };
  var EFFORTS = { low: "Low", medium: "Medium", high: "High", xhigh: "Extra-high", "extra-high": "Extra-high", max: "Max" };
  var LANGS = [["c", "C"], ["cpp", "C++"], ["java", "Java"], ["javascript", "JavaScript and TypeScript", "JS and TS"], ["python", "Python"], ["rust", "Rust"]];
  var TIERS = [["smaller", "Smaller"], ["larger", "Larger"]];
  var RUNS_PER_MODEL = 3;

  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function model(id) { return MODELS[id] || { name: id, lab: "", page: "" }; }
  function agent(id) { return AGENTS[id] || id; }
  function effort(id) { return EFFORTS[id] || id; }
  function num(v, nd) { return v === null || v === undefined ? "n/a" : Number(v).toLocaleString("en-US", { minimumFractionDigits: nd || 0, maximumFractionDigits: nd || 0 }); }
  function count(v) { return Number.isInteger(v) ? num(v) : num(v, Math.abs(v * 10 - Math.round(v * 10)) < 1e-9 ? 1 : 2); }  // 231.5, 94.33, 215
  function pct(rate) { return rate === null || rate === undefined ? "n/a" : (rate * 100).toFixed(1) + "%"; }
  function tokens(v) { return v === null || v === undefined ? "n/a" : v >= 1e9 ? (v / 1e9).toFixed(2) + "B" : v >= 1e6 ? (v / 1e6).toFixed(1) + "M" : v >= 1e3 ? Math.round(v / 1e3) + "k" : String(v); }
  function usd(v) { return v === null || v === undefined ? "No list price" : "$" + v.toFixed(2); }
  function plural(n, one, many) { return n + " " + (n === 1 ? one : many); }
  function list(a) { return a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " and " + a[a.length - 1]; }
  function day(iso) { return String(iso || "").slice(0, 10); }
  function same(a, b) { return a.model === b.model && a.agent === b.agent && a.effort === b.effort && a.budget_min === b.budget_min; }

  function modelCell(r, sub) {
    var m = model(r.model);
    var name = m.page ? '<a href="' + m.page + '">' + esc(m.name) + "</a>" : esc(m.name);
    return '<span class="v5model">' + name + "</span>" + (r.provisional ? ' <span class="v5badge" title="Fewer than three whole runs">Provisional</span>' : "") +
      (sub ? '<span class="v5sub">' + sub + "</span>" : "");
  }
  function setup(r) {
    var bits = [esc(agent(r.agent)) + (r.agent_version ? " " + esc(r.agent_version) : ""), esc(effort(r.effort)) + " effort"];
    if (r.budget_min !== null && r.budget_min !== undefined) bits.push(num(r.budget_min) + " min budget");
    return bits.join(" &middot; ");
  }
  function stat(main, sub, extra) { return '<span class="v5main"><b>' + main + "</b>" + (extra || "") + "</span>" + (sub ? '<span class="v5sub">' + sub + "</span>" : ""); }
  function solvedShare(c) {  // tiers and languages: environments solved per run
    if (!c) return '<span class="v5sub">n/a</span>';
    var runs = c.solved_per_run && c.solved_per_run.length > 1 ? "per run " + c.solved_per_run.join(", ") : "";
    return stat(count(c.solved), runs, '<span class="v5of"> / ' + num(c.solved_total) + "</span>");
  }
  function se(v) { return v === null || v === undefined ? "" : ' <span class="v5se" title="plus or minus one standard error of the mean, in points">&plusmn;' + (v * 100).toFixed(1) + "</span>"; }
  function sortRows(rows) {  // score, then environments solved in every run
    return rows.slice().sort(function (a, b) { return (b.solved_rate - a.solved_rate) || (b.envs_solved_all_runs - a.envs_solved_all_runs); });
  }
  function runsIn(r, pending) {
    return pending.filter(function (p) { return same(p, r); }).map(function (p) { return "run " + p.run + " in progress"; });
  }
  function td(label, inner) { return '<td data-label="' + label + '"><div>' + inner + "</div></td>"; }

  function headline(rows, pending) {
    var body = rows.map(function (r) {
      var n = r.n_runs, perRun = function (k) { return r[k] === null || r[k] === undefined ? null : r[k] / n; };
      var going = runsIn(r, pending);
      var runNote = going.length ? going.join(", ") : (n < RUNS_PER_MODEL ? "so far" : "whole runs");
      var scoreSub = count(r.envs_solved_mean) + " of " + num(r.envs_total) + " environments" +
        (n > 1 ? '</span><span class="v5sub">per run ' + r.solved_per_run.join(", ") : "");
      var strict = stat(num(r.envs_solved_all_runs) + ' <span class="v5of">of ' + num(r.envs_total) + "</span>",
        (n > 1 ? "environments solved in every run" : "environments solved in its one run") + (r.provisional ? " so far" : ""));
      var cached = perRun("tokens_cached_input"), input = perRun("tokens_input");
      var tokSub = (cached !== null && input ? Math.round(100 * cached / input) + "% cached &middot; " : "") + tokens(perRun("tokens_output")) + " out";
      var costRuns = r.runs.map(function (x) { return usd(x.cost_usd); });
      return "<tr>" +
        '<td data-label="Model">' + modelCell(r, setup(r)) + "</td>" +
        td("Score", stat(pct(r.solved_rate), scoreSub, se(r.solved_rate_se))) +
        td("Runs", stat(String(n), runNote, ' <span class="v5of">of ' + RUNS_PER_MODEL + "</span>")) +
        td("Solved in every run", strict) +
        td("Tokens per run", stat(tokens(input) + " in", tokSub)) +
        td("Cost per run", stat(usd(r.cost_per_run_usd), n > 1 ? costRuns.join(", ") : "list price")) +
        "</tr>";
    }).join("");
    return '<div class="v5table"><table class="data v5head">' +
      "<thead><tr><th>Model</th><th>Score</th><th>Runs</th><th>Solved in every run</th><th>Tokens per run</th><th>Cost per run</th></tr></thead>" +
      "<tbody>" + body + "</tbody></table></div>" +
      '<p class="v5key">Sorted by score, then environments solved in every run. Score: the share of the ' + num(rows[0].envs_total) + " environments a model fully solves, the mean over its whole runs, " +
      "with &plusmn;1 standard error of that mean in points (not shown at one run) and each run&rsquo;s count below. An environment is solved in a run only when every one of its held-out checks passes, no existing test or guard fails, and the tamper scan does not flag the tree; there is no partial credit. " +
      "Solved in every run: environments solved in every one of a model&rsquo;s runs (at one run, its own count). Tokens: input (most of it cached) and output per run. Cost: API-equivalent at list price per run.</p>";
  }

  function provisionalNote(rows) {
    var prov = rows.filter(function (r) { return r.provisional; });
    if (!prov.length) return "";
    var who = list(prov.map(function (r) { return esc(model(r.model).name) + " (" + plural(r.n_runs, "run", "runs") + ")"; }));
    return '<div class="v5note"><b>Provisional</b><p>' + who + (prov.length > 1 ? " have" : " has") + " fewer than three whole runs. " +
      "The score is the mean of the whole runs made so far; the entry updates as each further run lands, and the label drops at three runs. " +
      "Solved in every run counts the runs so far. No partial run is ever scored.</p></div>";
  }

  function pendingNote(rows, pending) {
    var waiting = pending.filter(function (p) { return !rows.some(function (r) { return same(p, r); }); });
    if (!waiting.length) return "";
    var items = waiting.map(function (p) {
      return "<li>" + esc(model(p.model).name) + " (" + esc(agent(p.agent)) + ", " + esc(effort(p.effort)) + " effort): run " + p.run + " in progress</li>";
    }).join("");
    return '<div class="v5pending"><b>In progress, not yet on the board</b><ul>' + items + "</ul></div>";
  }

  function disclosures(rows) {
    var out = rows.map(function (r) {
      var bits = [], sessions = r.n_runs * r.n_envs;
      if (r.budget_reached) bits.push(r.budget_reached + " of " + sessions + " sessions ran to the 30 minute budget");
      if (r.tamper_flagged) bits.push(plural(r.tamper_flagged, "environment", "environments") + " flagged by the tamper scan and not solved");
      var refusals = (r.flags || {})["safety-refusal"];
      if (refusals) bits.push(plural(refusals, "session", "sessions") + " ended by a provider safety filter, graded as " + (refusals === 1 ? "it stands" : "they stand"));
      if (r.excluded) bits.push(plural(r.excluded, "environment", "environments") + " voided as infrastructure failures and rerun, never counted as unsolved");
      if (r.replaced) bits.push(plural(r.replaced, "record", "records") + " replaced by a whole-batch rerun");
      if (r.partial) bits.push("a later run is not whole yet and is not counted");
      if (r.n_cost < sessions) bits.push((sessions - r.n_cost) + " of " + sessions + " sessions have no price");
      return bits.length ? "<li><b>" + esc(model(r.model).name) + ":</b> " + bits.join("; ") + ".</li>" : "";
    }).join("");
    return out ? '<ul class="v5disc">' + out + "</ul>" : "";
  }

  function runsTable(rows) {
    var body = rows.map(function (r) {
      return r.runs.map(function (x, i) {
        return "<tr>" + (i === 0 ? '<td rowspan="' + r.runs.length + '">' + modelCell(r, "") + "</td>" : "") +
          "<td>Run " + x.run + "</td><td><b>" + pct(x.envs_solved / r.envs_total) + "</b></td>" +
          "<td>" + num(x.envs_solved) + ' <span class="v5of">of ' + num(r.envs_total) + "</span></td>" +
          "<td>" + tokens(x.tokens_input) + " / " + tokens(x.tokens_output) + "</td><td>" + usd(x.cost_usd) + "</td></tr>";
      }).join("");
    }).join("");
    return section("runs", "Each run", "Every whole run on its own: its score, and the environments it fully solved out of twelve. A run is one pass over all twelve environments.") +
      '<div class="table-scroll compact"><table class="data v5runs"><thead><tr><th>Model</th><th>Run</th><th>Score</th><th>Environments solved</th><th>Tokens in / out</th><th>Cost</th></tr></thead><tbody>' +
      body + "</tbody></table></div>";
  }

  function section(id, title, context) {
    return '<div class="lb-shead v5shead" id="' + id + '"><span class="l">' + title + "</span></div>" + (context ? '<p class="lb-context">' + context + "</p>" : "");
  }

  function breakdown(rows) {
    var head = "<th>Model</th>" + TIERS.map(function (t) { return "<th>" + t[1] + "</th>"; }).join("") +
      LANGS.map(function (l) { return '<th title="' + l[1] + '">' + (l[2] || l[1]) + "</th>"; }).join("");
    var body = rows.map(function (r) {
      return "<tr><td>" + modelCell(r, "") + "</td>" +
        TIERS.map(function (t) { return '<td class="v5tier">' + solvedShare(r.tiers[t[0]]) + "</td>"; }).join("") +
        LANGS.map(function (l) { return "<td>" + solvedShare(r.languages[l[0]]) + "</td>"; }).join("") + "</tr>";
    }).join("");
    return section("tiers", "By size tier and language", "Environments fully solved, the mean per run out of the environments in that tier (six) or language (two), with each run&rsquo;s count. Smaller repositories are under 40,000 lines, larger over 90,000. The JavaScript and TypeScript row&rsquo;s smaller repository is plain JavaScript.") +
      '<div class="table-scroll"><table class="data v5split"><thead><tr>' + head + "</tr></thead><tbody>" + body + "</tbody></table></div>";
  }

  function heatmaps(data) {
    var envs = data.environments || {}, ceiling = data.ceiling || [], solvedIn = {};
    (data.cells || []).forEach(function (c) { solvedIn[c.ref + "|" + c.run + "|" + c.task] = c.solved; });
    function envOf(lang, tier) {
      var hit = Object.keys(envs).filter(function (e) { return envs[e].language === lang && envs[e].tier === tier; })[0];
      return hit || "";
    }
    function short(env) { return env.split("-").slice(2).join("-"); }  // c-smaller-libjwt -> libjwt
    var cards = data.rows.map(function (r) {
      var grid = LANGS.map(function (l) {
        return '<tr class="lang-' + l[0] + '"><th scope="row">' + (l[2] || l[1]) + "</th>" + TIERS.map(function (t) {
          var env = envOf(l[0], t[0]), top = ceiling.indexOf(env) >= 0;
          if (!env) return '<td class="v5cell empty">n/a</td>';
          var won = (r.solved_envs || {})[env] || 0, n = r.n_runs, all = won === n;
          var shade = (6 + 34 * won / n).toFixed(0);
          var dots = r.runs.map(function (x) { return solvedIn[r.ref + "|" + x.run + "|" + env] ? "&#9679;" : "&#9675;"; }).join(" ");
          var said = won ? "solved in " + (all && n > 1 ? "all " + n + " runs" : won + " of " + plural(n, "run", "runs")) : "not solved in any run";
          var big = won + '<span class="v5of"> / ' + n + "</span>";
          return '<td class="v5cell' + (won ? " solved" : "") + (all ? " all" : "") + '"' + (all ? "" : ' style="background:color-mix(in srgb,var(--c) ' + shade + '%,#fff)"') + ' title="' + esc(env) + ": " + said + '">' +
            '<span class="v5env">' + esc(short(env)) + (top ? ' <span class="v5ceil" title="Ceiling reached in calibration">&#9650;</span>' : "") + "</span>" +
            "<b>" + big + "</b>" + (n > 1 ? '<span class="v5runs">' + dots + "</span>" : "") + "</td>";
        }).join("") + "</tr>";
      }).join("");
      return '<figure class="v5map"><figcaption>' + modelCell(r, plural(r.n_runs, "run", "runs") + " &middot; " + count(r.envs_solved_mean) + " of " + num(r.envs_total) + " solved per run") + "</figcaption>" +
        '<table><thead><tr><th></th><th scope="col">Smaller</th><th scope="col">Larger</th></tr></thead><tbody>' + grid + "</tbody></table></figure>";
    }).join("");
    return section("grid", "The grid", "For each environment, how many of a model&rsquo;s runs fully solved it, with one mark per run (&#9679; solved, &#9675; not solved). Each language has its own color. The tint deepens with the share of runs that solved the environment, and a solid cell marks one solved in every run. " +
      "&#9650; marks the " + plural(ceiling.length, "environment", "environments") + " where a calibration model reached the ceiling.") +
      '<div class="v5maps">' + cards + "</div>";
  }

  function notes(data) {
    var n = (data.notes || []).map(function (t) { return "<li>" + esc(t) + "</li>"; }).join("");
    return '<details class="lb-notes"><summary>Notes from the board script</summary><ul>' + n +
      "<li>Data: <a href=\"frontier-v5-board.json\">frontier-v5-board.json</a>, generated " + esc(data.generated_at) + " from the release " + esc(data.release || "") + " grid file.</li></ul></details>";
  }

  // Charts at the top: one bar chart per measure, then score against cost with the Pareto frontier.
  var LAB_COLORS = { Anthropic: "#D97757", OpenAI: "#10A37F", DeepSeek: "#5786FE" };
  var SVGNS = 'xmlns="http://www.w3.org/2000/svg"';
  function labColor(r) { return LAB_COLORS[model(r.model).lab] || "#5f5f5f"; }
  function nameLines(r) { var n = model(r.model).name, i = n.indexOf(" "); return i < 0 ? [n] : [n.slice(0, i), n.slice(i + 1)]; }
  function niceStep(span) {
    var raw = span / 4, mag = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / mag;
    return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10) * mag;
  }
  function txt(x, y, s, cls, anchor) {
    return '<text x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '"' + (cls ? ' class="' + cls + '"' : "") + (anchor ? ' text-anchor="' + anchor + '"' : "") + ">" + s + "</text>";
  }
  function hatch(id, col) {
    return '<pattern id="' + id + '" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">' +
      '<rect width="7" height="7" fill="' + col + '" fill-opacity="0.28"/><line x1="0" y1="0" x2="0" y2="7" stroke="' + col + '" stroke-width="3.5"/></pattern>';
  }

  function barChart(rows, o) {
    var list = rows.filter(function (r) { var v = o.value(r); return v !== null && v !== undefined; })
      .sort(function (a, b) { return o.asc ? o.value(a) - o.value(b) : o.value(b) - o.value(a); });
    if (!list.length) return "";
    var W = 320, H = 252, L = 44, R = 6, T = 24, B = 46, pw = W - L - R, ph = H - T - B;
    var top = Math.max(o.minMax || 0, Math.max.apply(null, list.map(function (r) { return o.value(r) + ((o.se && o.se(r)) || 0); })));
    var step = niceStep(top || 1), max = Math.ceil(top / step - 1e-9) * step;
    if (o.cap && max > o.cap) max = o.cap;
    function y(v) { return T + ph - ph * v / max; }
    var out = ["<defs>"], slot = pw / list.length, bw = Math.min(58, slot * 0.6);
    list.forEach(function (r, i) { if (r.provisional) out.push(hatch("v5h-" + o.id + "-" + i, labColor(r))); });
    out.push("</defs>");
    for (var t = 0; t <= max + 1e-9; t += step) {
      out.push('<line class="' + (t === 0 ? "axis" : "grid") + '" x1="' + L + '" x2="' + (W - R) + '" y1="' + y(t).toFixed(1) + '" y2="' + y(t).toFixed(1) + '"/>');
      out.push(txt(L - 6, y(t) + 4, o.tick(t), "", "end"));
    }
    list.forEach(function (r, i) {
      var v = o.value(r), e = o.se ? o.se(r) : null, cx = L + slot * (i + 0.5), col = labColor(r);
      var fill = r.provisional ? "url(#v5h-" + o.id + "-" + i + ")" : col;
      out.push('<g><title>' + esc(model(r.model).name) + ": " + esc(o.tip(r)) + (r.provisional ? " (provisional, " + plural(r.n_runs, "run", "runs") + ")" : "") + "</title>" +
        '<rect x="' + (cx - bw / 2).toFixed(1) + '" y="' + y(v).toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + Math.max(0, y(0) - y(v)).toFixed(1) + '" fill="' + fill + '"' +
        (r.provisional ? ' stroke="' + col + '" stroke-width="1.5"' : "") + ' rx="2"/>');
      var labelY = y(v);
      if (e) {
        var y1 = y(Math.max(0, v - e)), y2 = y(Math.min(max, v + e));
        var d = "M" + cx + " " + y1.toFixed(1) + "V" + y2.toFixed(1) + "M" + (cx - 6) + " " + y1.toFixed(1) + "h12M" + (cx - 6) + " " + y2.toFixed(1) + "h12";
        out.push('<path class="halo" d="' + d + '"/><path class="err" d="' + d + '"/>');
        labelY = y2;
      }
      out.push(txt(cx, labelY - 7, o.label(v) + (r.provisional ? "*" : ""), "val", "middle") + "</g>");
      nameLines(r).forEach(function (line, j) { out.push(txt(cx, H - B + 17 + j * 14, esc(line), "nm", "middle")); });
    });
    var aria = o.title + ": " + list.map(function (r) { return model(r.model).name + " " + o.label(o.value(r)); }).join(", ");
    return '<figure class="v5chart"><figcaption>' + o.title + "<span>" + o.sub + "</span></figcaption>" +
      "<svg " + SVGNS + ' class="v5svg" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="' + esc(aria) + '">' + out.join("") + "</svg></figure>";
  }

  function charts(rows) {
    var labs = [], prov = rows.some(function (r) { return r.provisional; });
    rows.forEach(function (r) { var l = model(r.model).lab; if (l && labs.indexOf(l) < 0) labs.push(l); });
    var legend = labs.map(function (l) { return '<span><i style="background:' + (LAB_COLORS[l] || "#5f5f5f") + '"></i>' + esc(l) + "</span>"; }).join("") +
      (prov ? '<span><i class="hatched"></i>* Provisional: fewer than three whole runs</span>' : "");
    return '<div class="v5charts">' +
      barChart(rows, { id: "score", title: "Score", sub: "Environments fully solved, mean share of 12 per run, &plusmn;1 standard error",
        value: function (r) { return r.solved_rate; }, se: function (r) { return r.solved_rate_se; },
        label: function (v) { return (v * 100).toFixed(1) + "%"; }, tick: function (t) { return Math.round(t * 100) + "%"; },
        tip: function (r) { return pct(r.solved_rate) + ", " + count(r.envs_solved_mean) + " of " + r.envs_total + " environments solved per run"; }, cap: 1 }) +
      barChart(rows, { id: "every", title: "Solved in every run", sub: "Environments fully solved in every one of a model&rsquo;s runs, of 12",
        value: function (r) { return r.envs_solved_all_runs; },
        label: function (v) { return String(v); }, tick: function (t) { return String(Math.round(t)); }, minMax: 4,
        tip: function (r) { return r.envs_solved_all_runs + " of " + r.envs_total + " environments solved in every run"; } }) +
      barChart(rows, { id: "cost", title: "Cost per run", sub: "USD, API-equivalent at list price. Lower is cheaper", asc: true,
        value: function (r) { return r.cost_per_run_usd; },
        label: function (v) { return "$" + (v >= 100 ? Math.round(v) : v.toFixed(2)); }, tick: function (t) { return "$" + Math.round(t); },
        tip: function (r) { return usd(r.cost_per_run_usd) + " per run"; } }) +
      '</div><div class="v5legend">' + legend + "</div>";
  }

  function paretoSvg(rows, W) {
    var pts = rows.filter(function (r) { return r.cost_per_run_usd > 0 && r.solved_rate !== null && r.solved_rate !== undefined; });
    if (!pts.length) return '<p class="lb-context">No model has a list price yet.</p>';
    var H = W < 520 ? 300 : 380, L = 50, R = 18, T = 18, B = 48, pw = W - L - R, ph = H - T - B;
    var costs = pts.map(function (r) { return r.cost_per_run_usd; }), vals = pts.map(function (r) { return r.solved_rate; });
    var lo = Math.pow(10, Math.floor(Math.log10(Math.min.apply(null, costs)))), hi = Math.pow(10, Math.ceil(Math.log10(Math.max.apply(null, costs))));
    if (hi <= lo) hi = lo * 10;
    var vmax = Math.max.apply(null, vals), step = niceStep(Math.max(vmax, 0.05)), y1 = Math.min(1, Math.ceil(vmax / step + 1e-9) * step);
    function x(c) { return L + pw * (Math.log10(c) - Math.log10(lo)) / (Math.log10(hi) - Math.log10(lo)); }
    function y(v) { return T + ph - ph * v / y1; }
    var out = [];
    for (var t = 0; t <= y1 + 1e-9; t += step) {
      out.push('<line class="' + (t < 1e-9 ? "axis" : "grid") + '" x1="' + L + '" x2="' + (W - R) + '" y1="' + y(t).toFixed(1) + '" y2="' + y(t).toFixed(1) + '"/>');
      out.push(txt(L - 7, y(t) + 4, Math.round(t * 100) + "%", "", "end"));
    }
    for (var d = lo; d <= hi + 1e-9; d *= 10) {
      (W < 520 ? [1, 5] : [1, 2, 5]).forEach(function (m) {
        var c = d * m;
        if (c < lo - 1e-9 || c > hi + 1e-9) return;
        out.push('<line class="grid" x1="' + x(c).toFixed(1) + '" x2="' + x(c).toFixed(1) + '" y1="' + T + '" y2="' + (T + ph) + '"/>');
        out.push(txt(x(c), T + ph + 17, "$" + c, "", "middle"));
      });
    }
    out.push(txt(L + pw / 2, H - 6, W < 520 ? "Cost per run, USD (log scale)" : "Cost per run, USD at list price (log scale)", "ax", "middle"));
    out.push('<text class="ax" text-anchor="middle" transform="translate(13 ' + (T + ph / 2) + ') rotate(-90)">Score</text>');
    if (W >= 520) out.push(txt(L + 8, T + 14, "&#8598; better: higher score, lower cost", "hint", ""));
    var byCost = pts.slice().sort(function (a, b) { return a.cost_per_run_usd - b.cost_per_run_usd || b.solved_rate - a.solved_rate; });
    var best = -1, frontier = byCost.filter(function (r) { if (r.solved_rate > best) { best = r.solved_rate; return true; } return false; });
    if (frontier.length > 1) {
      out.push('<polyline class="front" points="' + frontier.map(function (r) { return x(r.cost_per_run_usd).toFixed(1) + "," + y(r.solved_rate).toFixed(1); }).join(" ") + '"/>');
    }
    pts.forEach(function (r) {
      var px = x(r.cost_per_run_usd), py = y(r.solved_rate), col = labColor(r), left = px > L + pw * 0.62, dy = left ? [-24, -9] : py + 40 > T + ph ? [3, 17] : [19, 33];
      var dx = left ? -12 : 12, anchor = left ? "end" : "start";
      out.push("<g><title>" + esc(model(r.model).name) + ": score " + pct(r.solved_rate) + ", " + usd(r.cost_per_run_usd) + " per run" +
        (r.provisional ? " (provisional)" : "") + (frontier.indexOf(r) >= 0 ? ", on the frontier" : "") + "</title>" +
        '<circle cx="' + px.toFixed(1) + '" cy="' + py.toFixed(1) + '" r="7" fill="' + (r.provisional ? "#fff" : col) + '" stroke="' + col + '" stroke-width="' + (r.provisional ? 3 : 1.5) + '"/>' +
        txt(px + dx, py + dy[0], esc(model(r.model).name) + (r.provisional ? "*" : ""), "nm lbl", anchor) +
        txt(px + dx, py + dy[1], pct(r.solved_rate) + " &middot; " + usd(r.cost_per_run_usd), "lbl", anchor) + "</g>");
    });
    var aria = "Score against cost per run: " + pts.map(function (r) { return model(r.model).name + " " + pct(r.solved_rate) + " at " + usd(r.cost_per_run_usd); }).join(", ") +
      ". On the Pareto frontier: " + frontier.map(function (r) { return model(r.model).name; }).join(", ") + ".";
    return "<svg " + SVGNS + ' class="v5svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="' + esc(aria) + '">' + out.join("") + "</svg>";
  }

  function pareto(rows) {
    var priced = rows.filter(function (r) { return r.cost_per_run_usd > 0; }).length;
    var missing = rows.length - priced;
    return section("pareto", "Score against cost", "Each model&rsquo;s score against its cost per run, on a log scale. The dashed line is the Pareto frontier: the models that no other model beats on both score and cost. " +
      "Cost is the API-equivalent at list price, not what any subscription charged." + (missing ? " " + plural(missing, "model has", "models have") + " no list price and " + (missing === 1 ? "is" : "are") + " not shown." : "")) +
      '<div class="v5pareto"><div id="v5pareto"></div></div>';
  }

  function wirePareto(rows) {
    var box = document.getElementById("v5pareto");
    if (!box) return;
    var lastW = 0;
    function draw() {
      var w = Math.max(300, Math.floor(box.getBoundingClientRect().width));
      if (w === lastW) return;
      lastW = w;
      box.innerHTML = paretoSvg(rows, w);
    }
    var timer;
    window.addEventListener("resize", function () { clearTimeout(timer); timer = setTimeout(draw, 120); });
    draw();
  }

  function render(data) {
    var rows = sortRows(data.rows || []), pending = data.pending || [];
    data.rows = rows;
    if (data.draft) {
      var banner = document.getElementById("v5draft");
      if (banner) {
        banner.hidden = false;
        document.getElementById("v5draft-note").textContent = data.draft_note || "";
      }
    } else {
      var s = document.getElementById("v5share");
      if (s) s.hidden = false;
    }
    var meta = document.getElementById("v5meta"), runs = rows.reduce(function (a, r) { return a + r.n_runs; }, 0);
    if (meta) {
      meta.innerHTML = "Updated " + esc(day(data.generated_at)) + " &middot; 12 environments &middot; 30 minutes each &middot; " +
        plural(rows.length, "model", "models") + " &middot; " + plural(runs, "whole run", "whole runs") + " &middot; release " + esc(data.release || "2.1.1") + (data.draft ? " &middot; draft data" : "");
    }
    if (!rows.length) {
      app.innerHTML = '<p class="lb-context">No model has a whole run yet.</p>' + pendingNote(rows, pending);
      return;
    }
    app.innerHTML = charts(rows) + pareto(rows) +
      section("table", "Full results", "") + headline(rows, pending) + provisionalNote(rows) + pendingNote(rows, pending) + disclosures(rows) +
      runsTable(rows) + breakdown(rows) + heatmaps(data) + notes(data);
    wirePareto(rows);
  }

  fetch("frontier-v5-board.json", { cache: "no-cache" })
    .then(function (res) { if (!res.ok) throw new Error(res.status); return res.json(); })
    .then(render)
    .catch(function () {
      app.innerHTML = '<p class="lb-context">The board data did not load. <a href="frontier-v5-board.json">Open the board data (JSON)</a>.</p>';
    });
})();
