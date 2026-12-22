"""Write the home page's result blocks from the published Frontier v4 board data.

The steel V and the cost rods both come from assets/data/swe-v4-board.json, so the home page
cannot drift from the leaderboard. Run with --check to verify that index.html is current.
"""

import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = ROOT / "index.html"
V4 = ROOT / "assets/data/swe-v4-board.json"
EFFORTS = {"low": "Low", "medium": "Medium", "high": "High", "extra-high": "Extra-high", "max": "Max", "default": "Default"}
STEPS = ["low", "medium", "high", "extra-high", "max"]
WORDS = ["none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
BAR, PITCH = 60, 69  # the V's own units: a bar's width and the distance between bars, as in forge.js


def word(n):
    return WORDS[n] if 0 <= n <= 12 else str(n)


def listed(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def bars(board):
    """The twelve bars of the V, left arm outer to inner, then right arm outer to inner: (model, lowest effort that passed all 23)."""
    lowest = {}
    for c in board["columns"]:
        if c["passed"] == c["passed_of"] == 23 and c["effort"] in STEPS:
            step = STEPS.index(c["effort"])
            lowest[c["model"]] = min(step, lowest.get(c["model"], step))
    if len(lowest) != 12:
        raise SystemExit(f"{len(lowest)} models passed every Frontier v4 task, and the V has twelve bars; the hero needs a new design")
    # inner bars are short, so within an effort level the longer names go outside
    order = sorted(lowest, key=lambda m: (lowest[m], -len(m), m))
    right = sorted(order[6:], key=lambda m: (-lowest[m], -len(m), m))
    return [(m, lowest[m]) for m in order[:6] + right]


def shares(board):
    return [round((step + 1) / len(STEPS), 2) for _, step in bars(board)]


def names(board):
    """The model names along the bars, in the same space as assets/art/steel-v.webp."""
    out, center = [], BAR / 2
    for i, (model, _) in enumerate(bars(board)):
        k, right, y = i % 6, i >= 6, 26
        x = k * PITCH + center + y / 3 ** 0.5
        out.append(f'<text transform="translate({900 - x if right else x:.1f} {y}) rotate({-60 if right else 60})" dy=".35em">{html.escape(model)}</text>')
    said = "; ".join(f"{EFFORTS[STEPS[s]]}: {listed([m for m, step in bars(board) if step == s])}" for s in range(len(STEPS)))
    return f'<svg viewBox="-100 -160 1100 940" role="img" aria-label="The lowest reasoning effort at which each model passed all 23 Frontier v4 tasks. {html.escape(said)}."><g class="left">' + "".join(out[:6]) + '</g><g class="right">' + "".join(out[6:]) + "</g></svg>"


def hero(board):
    key = "".join(f'<li><i style="--s:{i + 1}"></i>{EFFORTS[s]}</li>' for i, s in enumerate(STEPS))
    return "\n".join([
        '<section class="hero">',
        f'  <div class="steel" data-forge="{",".join(f"{s:g}" for s in shares(board))}">',
        '    <img src="assets/art/steel-v.webp" width="1650" height="1410" alt="" fetchpriority="high">',
        "    " + names(board),
        "  </div>",
        '  <div class="hero-text">',
        "    <h1>Tools for everyone to build evals and run benchmarks.</h1>",
        "    <p>VulcanBench is an open-source harness that runs AI models on real work and grades the result. Use it to run a public suite, or to test models on tasks of your own.</p>",
        '    <div class="cta"><a class="btn primary" href="https://github.com/morganlinton/VulcanBench">Get the tools on GitHub</a><a class="btn" href="eval-suite-builder.html">Join the Eval Studio waitlist</a></div>',
        "  </div>",
        '  <div class="suites">',
        '    <a href="leaderboard.html"><small>The core suite we are known for</small><b>Frontier</b><span>AI models at every effort level, on real tasks engineers would do. No weird puzzles or exotic math problems. The v4 results are up, and v5 is coming soon.</span></a>',
        '    <a href="ai-safety.html"><small>The next suite, in development</small><b>AI Safety</b><span>Can you trust a model with your email, computer, code and money?</span></a>',
        "  </div>",
        "</section>",
        '<div class="reading"><div class="wrap-wide">',
        "  <p>Each bar is one of the twelve models that passed all 23 Frontier v4 tasks. Steel changes color as it heats: here the color climbs as far as the reasoning effort the model needed.</p>",
        f'  <ul class="temper-key" aria-label="Reasoning effort, from least to most">{key}</ul>',
        "</div></div>"])


def costs(board):
    full = [c for c in board["columns"] if c["passed"] == c["passed_of"] == 23]
    priced = {}
    for c in full:
        if c["usd"] is not None and (c["model"] not in priced or c["usd"] < priced[c["model"]]["usd"]):
            priced[c["model"]] = c
    rows = sorted(priced.values(), key=lambda c: c["usd"])
    unpriced = sorted({c["model"] for c in full} - set(priced))
    total = len({c["model"] for c in board["columns"]})
    top = rows[-1]["usd"]
    out = [f'<h2 class="wide">The same work can cost ${rows[0]["usd"]:.2f} a task, or ${top:.2f}.</h2>',
           '<div class="rods" role="list">']
    for c in rows:
        out.append(f'  <div class="rod" role="listitem"><span><b>{html.escape(c["model"])}</b> <small>{html.escape(c["lab"])}, {EFFORTS[c["effort"]]}</small></span>'
                   f'<span class="rod-bar" style="--w:{c["usd"] / top:.4f}"><i></i><b>${c["usd"]:.2f}</b></span></div>')
    out += ["</div>",
            f'<p class="note">Average API-equivalent cost per task at list price, at the cheapest effort level where the model passed the hidden tests on all 23 tasks (one run per task). '
            f"{total} models were measured; {word(total - len(rows) - len(unpriced))} never passed all 23"
            + (f", and {listed(unpriced)} did but {'has' if len(unpriced) == 1 else 'have'} no list price, so {'it is' if len(unpriced) == 1 else 'they are'} not drawn here" if unpriced else "")
            + ". Passing tests is half of the Frontier v4 combined score, which also counts code quality, lint and security. The newest models often passed by disassembling the original program.</p>",
            '<p class="more"><a class="btn primary" href="leaderboard.html">See the Frontier v4 leaderboard</a><a class="btn" href="methodology.html">How it is scored</a></p>']
    return "\n".join(out)


def render(page):
    board = json.loads(V4.read_text())
    for name, block in (("hero", hero(board)), ("costs", costs(board))):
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
