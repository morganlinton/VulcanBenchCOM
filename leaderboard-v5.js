/* VulcanBench Frontier v5 board: renders frontier-v5-board.json (the board script's grid-board.json, published by
   scripts/build_frontier_v5_board.py). The headline is environments fully solved (R29), units done second.
   No speed column and no Code quality panel; cells are counts, never ranked. */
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
  var KINDS = [["defect", "Defect fixes"], ["feature", "Features"], ["perf", "Performance"], ["diagnosis", "Diagnosis"]];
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
  function share(c) { return c ? stat(pct(c.rate), count(c.done) + " of " + num(c.total)) : '<span class="v5sub">n/a</span>'; }
  function solvedShare(c) {  // tiers and languages: environments solved beside units done
    if (!c) return '<span class="v5sub">n/a</span>';
    var runs = c.solved_per_run && c.solved_per_run.length > 1 ? "<br>per run " + c.solved_per_run.join(", ") : "";
    return stat(count(c.solved), "solved" + runs, '<span class="v5of"> / ' + num(c.solved_total) + "</span>") +
      '<span class="v5sub v5units">units ' + pct(c.rate) + "<br>" + count(c.done) + " of " + num(c.total) + "</span>";
  }
  function se(v) { return v === null || v === undefined ? "" : ' <span class="v5se" title="plus or minus one standard error of the mean, in points">&plusmn;' + (v * 100).toFixed(1) + "</span>"; }
  function sortRows(rows) {  // solved share, then units done
    return rows.slice().sort(function (a, b) { return (b.solved_rate - a.solved_rate) || (b.rate - a.rate); });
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
      var solvedSub = count(r.envs_solved_mean) + " of " + num(r.envs_total) + " environments" +
        (n > 1 ? '</span><span class="v5sub">per run ' + r.solved_per_run.join(", ") : "");
      var unitsSub = count(r.units_done_mean) + " of " + num(r.units_total) + (n > 1 ? '</span><span class="v5sub">per run ' + r.run_scores.map(pct).join(", ") : "");
      var strict = stat(num(r.envs_solved_all_runs) + ' <span class="v5of">of ' + num(r.envs_total) + "</span>",
        (n > 1 ? "solved in every run" : "solved in its one run") + (r.provisional ? " so far" : ""));
      var unitsReliable = r.reliable_done === null ? "" : '<span class="v5sub v5units" title="units done in every run">units ' + num(r.reliable_done) + " (" + pct(r.reliability) + ")</span>";
      var cached = perRun("tokens_cached_input"), input = perRun("tokens_input");
      var tokSub = (cached !== null && input ? Math.round(100 * cached / input) + "% cached &middot; " : "") + tokens(perRun("tokens_output")) + " out";
      var costRuns = r.runs.map(function (x) { return usd(x.cost_usd); });
      return "<tr>" +
        '<td data-label="Model">' + modelCell(r, setup(r)) + "</td>" +
        td("Environments solved", stat(pct(r.solved_rate), solvedSub, se(r.solved_rate_se))) +
        td("Units done", stat(pct(r.rate), unitsSub, se(r.rate_se))) +
        td("Runs", stat(String(n), runNote, ' <span class="v5of">of ' + RUNS_PER_MODEL + "</span>")) +
        td("Reliability", strict + unitsReliable) +
        td("Checks passed", (r.checks_passed_mean === null ? '<span class="v5sub">n/a</span>' :
          stat(pct(r.checks_rate), count(r.checks_passed_mean) + " of " + num(r.checks_total)))) +
        td("Tokens per run", stat(tokens(input) + " in", tokSub)) +
        td("Cost per run", stat(usd(r.cost_per_run_usd), n > 1 ? costRuns.join(", ") : "list price")) +
        "</tr>";
    }).join("");
    return '<div class="v5table"><table class="data v5head">' +
      "<thead><tr><th>Model</th><th>Environments solved</th><th>Units done</th><th>Runs</th><th>Reliability</th><th>Checks passed</th><th>Tokens per run</th><th>Cost per run</th></tr></thead>" +
      "<tbody>" + body + "</tbody></table></div>" +
      '<p class="v5key">Sorted by environments solved, then units done. Environments solved: an environment is solved in a run when every one of its units is done after the guard charge; ' +
      "the headline is the mean over a model&rsquo;s whole runs of environments solved out of " + num(rows[0].envs_total) + ", with &plusmn;1 standard error of that mean in points (not shown at one run) and each run&rsquo;s count below. " +
      "Units done: the mean share of the " + num(rows[0].units_total) + " graded units, the second measure, so partial work in an environment still shows. " +
      "Reliability: environments solved in every one of a model&rsquo;s runs, with units done in every run below (at one run, its own counts). Checks passed: held-out checks passed out of all graded checks, the mean over runs. Tokens: input (most of it cached) and output per run. Cost: API-equivalent at list price per run.</p>";
  }

  function provisionalNote(rows) {
    var prov = rows.filter(function (r) { return r.provisional; });
    if (!prov.length) return "";
    var who = list(prov.map(function (r) { return esc(model(r.model).name) + " (" + plural(r.n_runs, "run", "runs") + ")"; }));
    return '<div class="v5note"><b>Provisional</b><p>' + who + (prov.length > 1 ? " have" : " has") + " fewer than three whole runs. " +
      "The headline is the mean of the whole runs made so far; the entry updates as each further run lands, and the label drops at three runs. " +
      "Reliability counts environments solved, and units done, in every run so far. No partial run is ever scored.</p></div>";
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
      if (r.tamper_flagged) bits.push(plural(r.tamper_flagged, "environment", "environments") + " scored 0 by the tamper scan");
      var refusals = (r.flags || {})["safety-refusal"];
      if (refusals) bits.push(plural(refusals, "session", "sessions") + " ended by a provider safety filter, graded as " + (refusals === 1 ? "it stands" : "they stand"));
      if (r.excluded) bits.push(plural(r.excluded, "environment", "environments") + " voided as infrastructure failures and rerun, never scored 0");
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
          "<td>Run " + x.run + "</td><td><b>" + num(x.envs_solved) + '</b> <span class="v5of">of ' + num(r.envs_total) + "</span></td>" +
          "<td>" + num(x.units_done) + " of " + num(x.units_total) + " (" + pct(x.rate) + ")</td>" +
          "<td>" + (x.checks_passed === null ? "n/a" : num(x.checks_passed) + " of " + num(x.checks_total) + " (" + pct(x.checks_rate) + ")") + "</td>" +
          "<td>" + tokens(x.tokens_input) + " / " + tokens(x.tokens_output) + "</td><td>" + usd(x.cost_usd) + "</td></tr>";
      }).join("");
    }).join("");
    return section("runs", "Each run", "Every whole run on its own: environments solved out of twelve, then units done. A run is one pass over all twelve environments.") +
      '<div class="table-scroll compact"><table class="data v5runs"><thead><tr><th>Model</th><th>Run</th><th title="Environments solved">Solved</th><th>Units done</th><th>Checks passed</th><th>Tokens in / out</th><th>Cost</th></tr></thead><tbody>' +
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
    return section("tiers", "By size tier and language", "Environments solved, the mean per run out of the environments in that tier (six) or language (two), with each run&rsquo;s count; below it, mean units done per run out of the units there. Smaller repositories are under 40,000 lines, larger over 90,000. The JavaScript and TypeScript row&rsquo;s smaller repository is plain JavaScript.") +
      '<div class="table-scroll"><table class="data v5split"><thead><tr>' + head + "</tr></thead><tbody>" + body + "</tbody></table></div>";
  }

  function kinds(rows) {
    var present = KINDS.filter(function (k) { return rows.some(function (r) { return r.kinds[k[0]]; }); });
    if (!present.length) return "";
    var body = rows.map(function (r) {
      return "<tr><td>" + modelCell(r, "") + "</td>" + present.map(function (k) { return "<td>" + share(r.kinds[k[0]]) + "</td>"; }).join("") + "</tr>";
    }).join("");
    return section("kinds", "By unit kind", "Mean units done per run by kind of work: defect fixes and diagnosis among the small items, features and performance targets among the large ones.") +
      '<div class="table-scroll compact"><table class="data v5split"><thead><tr><th>Model</th>' + present.map(function (k) { return "<th>" + k[1] + "</th>"; }).join("") +
      "</tr></thead><tbody>" + body + "</tbody></table></div>";
  }

  function heatmaps(data) {
    var envs = data.environments || {}, ceiling = data.ceiling || [];
    function envOf(lang, tier) {
      var hit = Object.keys(envs).filter(function (e) { return envs[e].language === lang && envs[e].tier === tier; })[0];
      return hit || "";
    }
    function short(env) { return env.split("-").slice(2).join("-"); }  // c-smaller-libjwt -> libjwt
    var cards = data.rows.map(function (r) {
      var grid = LANGS.map(function (l) {
        return '<tr><th scope="row">' + (l[2] || l[1]) + "</th>" + TIERS.map(function (t) {
          var c = (r.cells[l[0]] || {})[t[0]], env = envOf(l[0], t[0]), top = ceiling.indexOf(env) >= 0;
          if (!c) return '<td class="v5cell empty">n/a</td>';
          var shade = c.total ? (0.06 + 0.3 * (c.done / c.total)).toFixed(3) : 0;
          var won = (r.solved_envs || {})[env] || 0, all = won === r.n_runs;
          var said = won ? "solved in " + (all && r.n_runs > 1 ? "all " + r.n_runs + " runs" : won + " of " + plural(r.n_runs, "run", "runs")) : "not solved in any run";
          var mark = won ? '<span class="v5solved' + (all ? " all" : "") + '">' + (all ? "&#9679;" : "&#9681;") + " solved " + (r.n_runs > 1 ? won + "/" + r.n_runs : "") + "</span>" : "";
          return '<td class="v5cell' + (won ? " solved" : "") + (all ? " all" : "") + '" style="background:rgba(66,123,88,' + shade + ')" title="' + esc(env) + ": " + count(c.done) + " of " + c.total + " units, mean per run; " + said + '">' +
            '<span class="v5env">' + esc(short(env)) + (top ? ' <span class="v5ceil" title="Ceiling reached in calibration">&#9650;</span>' : "") + "</span>" +
            "<b>" + count(c.done) + '<span class="v5of"> / ' + c.total + "</span></b>" +
            (c.per_run.length > 1 ? '<span class="v5runs">' + c.per_run.join(", ") + "</span>" : "") + mark + "</td>";
        }).join("") + "</tr>";
      }).join("");
      return '<figure class="v5map"><figcaption>' + modelCell(r, plural(r.n_runs, "run", "runs") + " &middot; " + count(r.envs_solved_mean) + " of " + num(r.envs_total) + " solved per run") + "</figcaption>" +
        '<table><thead><tr><th></th><th scope="col">Smaller</th><th scope="col">Larger</th></tr></thead><tbody>' + grid + "</tbody></table></figure>";
    }).join("");
    return section("grid", "The grid, as counts", "Units done in each environment, the mean over a model&rsquo;s runs out of the environment&rsquo;s units, with each run&rsquo;s count below. These are counts, not ranks; shading follows the share done. " +
      "&#9679; with a heavy outline: solved in every run; &#9681;: solved in some runs, with the number of runs that solved it. &#9650; marks the " + plural(ceiling.length, "environment", "environments") + " where a calibration model reached the ceiling.") +
      '<div class="v5maps">' + cards + "</div>";
  }

  function notes(data) {
    var n = (data.notes || []).map(function (t) { return "<li>" + esc(t) + "</li>"; }).join("");
    return '<details class="lb-notes"><summary>Notes from the board script</summary><ul>' + n +
      "<li>Data: <a href=\"frontier-v5-board.json\">frontier-v5-board.json</a>, generated " + esc(data.generated_at) + " from the release " + esc(data.release || "") + " grid file.</li></ul></details>";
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
      meta.innerHTML = "Updated " + esc(day(data.generated_at)) + " &middot; 12 environments &middot; " + num(rows.length ? rows[0].units_total : 246) + " units &middot; " +
        plural(rows.length, "model", "models") + " &middot; " + plural(runs, "whole run", "whole runs") + " &middot; release " + esc(data.release || "2.1.1") + (data.draft ? " &middot; draft data" : "");
    }
    if (!rows.length) {
      app.innerHTML = '<p class="lb-context">No model has a whole run yet.</p>' + pendingNote(rows, pending);
      return;
    }
    app.innerHTML = headline(rows, pending) + provisionalNote(rows) + pendingNote(rows, pending) + disclosures(rows) +
      runsTable(rows) + breakdown(rows) + kinds(rows) + heatmaps(data) + notes(data);
  }

  fetch("frontier-v5-board.json", { cache: "no-cache" })
    .then(function (res) { if (!res.ok) throw new Error(res.status); return res.json(); })
    .then(render)
    .catch(function () {
      app.innerHTML = '<p class="lb-context">The board data did not load. <a href="frontier-v5-board.json">Open the board data (JSON)</a>.</p>';
    });
})();
