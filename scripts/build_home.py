"""Write the home page's two result blocks from the published board data.

The Frontier v5 block comes from frontier-v5-board.json and the Frontier v4 cost block from
assets/data/swe-v4-board.json, so the home page cannot drift from the leaderboards.
Run with --check to verify that index.html is current.
"""

import argparse
import html
import json
import sys
from pathlib import Path

from build_art import BAR, GAP, arm

ROOT = Path(__file__).resolve().parent.parent
HOME = ROOT / "index.html"
V5 = ROOT / "frontier-v5-board.json"
V4 = ROOT / "assets/data/swe-v4-board.json"
MODELS = {"claude-fable-5-2": "Claude Fable 5.2", "gpt-6.2-sol": "GPT-6.2 Sol", "gpt-6.1-terra": "GPT-6.1 Terra",
          "deepseek-flash": "DeepSeek V4.1 Flash", "deepseek-v4.1-flash": "DeepSeek V4.1 Flash"}
AGENTS = {"codex": "Codex CLI", "claude-code": "Claude Code", "dsh": "DeepSeek Harness", "deepseek-harness": "DeepSeek Harness"}
LANGS = [("c", "C", "C"), ("cpp", "C++", "C++"), ("java", "Java", "Java"), ("javascript", "JS/TS", "JS"), ("python", "Python", "Py"), ("rust", "Rust", "Rust")]
EFFORTS = {"low": "Low", "medium": "Medium", "high": "High", "extra-high": "Extra-high", "max": "Max", "default": "Default"}
WORDS = ["none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]


def word(n):
    return WORDS[int(n)] if float(n).is_integer() and 0 <= n <= 12 else f"{n:.1f}"


def plural(n, noun):
    return f"{n} {noun}" + ("" if n == 1 else "s")


def chevrons(order, unsolved):
    """The logo's V as a chart: a chevron per language, smaller repository on the left arm, larger on the right."""
    out = []
    for i, task in enumerate(order):
        k, right = i % 6, i >= 6
        x, y = k * (BAR + GAP) + BAR / 2 + 18, 18 * 3 ** 0.5
        key, name, _ = LANGS[k]
        out.append(f'<g class="{"open" if task in unsolved else "lang-" + key}"><polygon points="{arm(k, right)}"/>'
                   f'<text transform="translate({900 - x if right else x:.0f} {y:.0f}) rotate({-60 if right else 60})"{" text-anchor=" + chr(34) + "end" + chr(34) if right else ""} dy=".35em">{html.escape(name)}</text></g>')
    left, right = ([LANGS[i % 6][1] for i, t in enumerate(order) if t not in unsolved and (i >= 6) == side] for side in (False, True))
    said = f"Solved at least once: {', '.join(left) or 'none'} among the smaller repositories; {', '.join(right) or 'none'} among the larger."
    return f'<svg viewBox="0 0 900 780" role="img" aria-label="{html.escape(said)}">' + "".join(out) + "</svg>"


def frontier_v5(board):
    if board["draft"]:
        raise SystemExit("frontier-v5-board.json is draft data; the home page shows published results only")
    rows = sorted(board["rows"], key=lambda r: (-r["solved_rate"], -r["envs_solved_all_runs"]))
    envs = {(e["tier"], e["language"]): task for task, e in board["environments"].items()}
    order = [envs[tier, lang] for tier in ("smaller", "larger") for lang, _, _ in LANGS]
    solved = {(c["ref"], c["task"], c["run"]): c["solved"] for c in board["cells"]}
    unsolved = [t for t in order if not any(v for (_, task, _), v in solved.items() if task == t)]
    best = max(run["envs_solved"] for r in rows for run in r["runs"])
    names = [f'<th scope="col" class="l{i % 6 if i >= 6 else i + 1}"><span class="full" aria-hidden="true">{html.escape(LANGS[i % 6][1])}</span><span class="short" aria-hidden="true">{LANGS[i % 6][2]}</span>'
             f'<span class="sr-only">{html.escape(task)}</span></th>' for i, task in enumerate(order)]
    out = ['<section class="topline"><div class="wrap-wide">',
           '  <div class="topline-text">',
           "    <h1>Tools for everyone to build evals and run benchmarks.</h1>",
           "    <p>VulcanBench is an open-source harness that runs AI models on real work and grades the result. Use it to run a public suite, or to test models on tasks of your own.</p>",
           '    <div class="cta"><a class="btn primary" href="https://github.com/morganlinton/VulcanBench">Get the tools on GitHub</a><a class="btn" href="eval-suite-builder.html">Join the Eval Studio waitlist</a></div>',
           '    <div class="suites">',
           '      <a href="leaderboard-v5.html"><small>The core suite we are known for</small><b>Frontier v5</b><span>Can a model finish real engineering work in 30 minutes?</span></a>',
           '      <a href="ai-safety.html"><small>The next suite, in development</small><b>AI Safety</b><span>Can you trust a model with your email, computer, code and money?</span></a>',
           "    </div>",
           "  </div>",
           '  <figure class="vee">',
           "    " + chevrons(order, unsolved),
           "    <figcaption>Frontier v5 so far. Each chevron is a language, with its smaller repository on the left arm and its larger one on the right. An arm is colored if any run solved it.</figcaption>",
           "  </figure>",
           "</div></section>",
           '<section class="results"><div class="wrap-wide">',
           f'  <h2 class="wide">Frontier v5: twelve real repositories, and no run has solved more than {word(best)}.</h2>',
           "  <p class=\"lede\">Each model gets 30 minutes in each repository, and its work is graded by tests it never sees. There is no partial credit: one failing check, and the "
           f"repository is not solved. {word(len(unsolved)).capitalize()} of the twelve went unsolved in every run on this board.</p>",
           '  <table class="solve">',
           '    <caption class="sr-only">Frontier v5: which of the twelve repositories each model fully solved, run by run</caption>',
           '    <colgroup><col class="who">' + "<col>" * 6 + '<col class="gap">' + "<col>" * 6 + '<col class="score"><col class="cost"></colgroup>',
           '    <thead>',
           '      <tr class="sizes"><td class="who"></td><th scope="colgroup" colspan="6">Smaller <small>under 40,000 lines</small></th><td class="gap"></td>'
           '<th class="larger" scope="colgroup" colspan="6">Larger <small>over 90,000 lines</small></th><td class="num"></td><td class="num"></td></tr>',
           '      <tr class="lang"><th class="who" scope="col"><span class="sr-only">Model</span></th>' + "".join(names[:6]) + '<td class="gap"></td>' + "".join(names[6:]) +
           '<th class="num" scope="col">Score</th><th class="num" scope="col">Cost per run</th></tr>',
           "    </thead>", "    <tbody>"]
    for r in rows:
        runs = [run["run"] for run in r["runs"]]
        cells = []
        for i, task in enumerate(order):
            marks = [solved[r["ref"], task, n] for n in runs]
            text = f"solved in {sum(marks)} of {plural(len(marks), 'run')}"
            cells.append(f'<td class="l{i % 6 if i >= 6 else i + 1} lang-{LANGS[i % 6][0]}" title="{html.escape(task)}: {text}"><span class="runs" aria-hidden="true">'
                         + "".join('<i class="on"></i>' if m else "<i></i>" for m in marks) + f'</span><span class="sr-only">{text}</span></td>')
        sub = "one run, provisional" if r["n_runs"] == 1 else f"mean of {r['n_runs']} runs" + (", provisional" if r["provisional"] else "")
        spread = plural(r["n_runs"], "run") if r["solved_rate_se"] is None else f"&plusmn;{r['solved_rate_se'] * 100:.1f}<span class=\"full\"> points</span>"
        cost = "n/a" if r["cost_per_run_usd"] is None else f"${r['cost_per_run_usd']:,.2f}"
        out.append(f'      <tr><th scope="row"><b>{html.escape(MODELS[r["model"]])}</b><span>{html.escape(AGENTS[r["agent"]])}, {sub}</span></th>'
                   + "".join(cells[:6]) + '<td class="gap"></td>' + "".join(cells[6:])
                   + f'<td class="num score">{r["solved_rate"] * 100:.1f}%<small><span class="short">score, </span>{spread}</small></td><td class="num cost">{cost}<small class="short">per run</small></td></tr>')
    early = [MODELS[r["model"]] for r in rows if r["provisional"]]
    caveat = f" {' and '.join(early)} {'has' if len(early) == 1 else 'have'} fewer than three runs so far, so the score is provisional." if early else ""
    out += ["    </tbody>", "  </table>",
            '  <p class="solve-key"><span><i class="on"></i>Fully solved in that run</span><span><i></i>Not solved</span><span>Each block is one repository, split into one bar per run</span></p>',
            f'  <p class="solve-note">{caveat.strip()}{" " if caveat else ""}Release {html.escape(board["release"])}, every model at its highest '
            "available effort. &plusmn; is one standard error over runs. Cost is API-equivalent at list price. The suite is hard by design: environments that every "
            "calibration model solved were replaced, and GPT-6.2 Sol and GPT-6.1 Terra were two of the three calibration models. In calibration, "
            f"{word(len(board['ceiling']))} of these twelve were finished at least once. <a class=\"story-link\" href=\"methodology.html#frontier-v5\">How the suite was built</a>.</p>",
            '  <p class="more"><a class="btn primary" href="leaderboard-v5.html">See the Frontier v5 leaderboard</a></p>',
            "</div></section>"]
    return "\n".join(out)


def frontier_v4(board):
    full = [c for c in board["columns"] if c["passed"] == c["passed_of"] == 23]
    priced = {}
    for c in full:
        if c["usd"] is not None and (c["model"] not in priced or c["usd"] < priced[c["model"]]["usd"]):
            priced[c["model"]] = c
    rows = sorted(priced.values(), key=lambda c: c["usd"])
    unpriced = sorted({c["model"] for c in full} - set(priced))
    total = len({c["model"] for c in board["columns"]})
    top = rows[-1]["usd"]
    labs = list(dict.fromkeys(c["lab"] for c in rows))
    out = [f'<h2 class="wide">{word(len(rows)).capitalize()} models can pass every Frontier v4 task. The cheapest does it for ${rows[0]["usd"]:.2f} a task, the dearest for ${top:.2f}.</h2>',
           '<p class="lab-key">' + "".join(f'<span class="lab-{lab.lower()}"><i></i>{html.escape(lab)}</span>' for lab in labs) + "</p>",
           '<div class="price" role="list">']
    for c in rows:
        out.append(f'  <div class="price-row lab-{c["lab"].lower()}" role="listitem"><span>{html.escape(c["model"])} <small>{EFFORTS[c["effort"]]}</small></span>'
                   f'<span class="price-bar"><i style="--w:{c["usd"] / top:.4f}"></i><b>${c["usd"]:.2f}</b></span></div>')
    out += ["</div>",
            f'<p class="note">Average API-equivalent cost per task at list price, at the cheapest effort level where the model passed the hidden tests on all 23 tasks (one run per task). '
            f"{total} models were measured; {word(total - len(rows) - len(unpriced))} never passed all 23"
            + (f", and {' and '.join(unpriced)} did but {'has' if len(unpriced) == 1 else 'have'} no list price" if unpriced else "")
            + ". Passing tests is half of the Frontier v4 combined score, which also counts code quality, lint and security. The newest models often passed by disassembling the original program, "
            'which is <a href="blog/04-building-frontier-v5.html">one reason the suite was replaced</a>. It is archived; do not compare it with Frontier v5.</p>',
            '<p class="more"><a class="btn" href="leaderboard.html">See all Frontier v4 results</a></p>']
    return "\n".join(out)


def render(page):
    for name, block in (("frontier-v5", frontier_v5(json.loads(V5.read_text()))), ("frontier-v4", frontier_v4(json.loads(V4.read_text())))):
        start, end = f"<!-- home-{name}:start -->", f"<!-- home-{name}:end -->"
        head, tail = page.index(start) + len(start), page.index(end)
        page = page[:head] + "\n" + block + "\n" + page[tail:]
    return page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if index.html is not current")
    args = parser.parse_args()
    page = HOME.read_text()
    built = render(page)
    if args.check:
        if built != page:
            sys.exit("index.html is not current; run python3 scripts/build_home.py")
        print("Home page results are current")
        return
    HOME.write_text(built)


if __name__ == "__main__":
    main()
