"""Refresh the two summit scenes and the homepage trace example from report 02."""

import argparse
import csv
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = ROOT / "index.html"
MOUNTAINS = ROOT / "behind-the-mountains.html"
TRACES = ROOT / "assets/data/report-02/runs-traces.csv"
ROUTE = ROOT / "assets/art/route.svg"
TASK = "legacy-blendcore-binary-parity"


def trace(row):
    effort = row["effort"]
    tests = int(row["test_runs"])
    # Intermediate actions and rounded times come from the two walkthroughs in report 02.
    steps = [("Start", "Read the code and specification")]
    if effort == "low":
        steps.append(("0.4 min", "Try inputs on the reference program"))
    steps.append((f'{float(row["min_to_inspect"]):.1f} min', "Inspect the machine code"))
    if effort == "extra-high":
        steps.append(("4.0 min", "Try batches of inputs before editing"))
    steps.append((f'{float(row["min_to_edit"]):.1f} min', "Make the first edit"))
    if effort == "low":
        steps.append(("3.0 min", "Compare outputs on random inputs"))
    else:
        steps.append(("8.7 min", "Check the rewrite and refine it"))
    steps.append((f'{float(row["minutes"]):.1f} min', "Finish the run"))
    timeline = "\n".join(f'          <li><span>{time}</span>{action}</li>' for time, action in steps)
    return f"""      <div id="view-{effort}" class="trace-run">
        <h4>{effort.capitalize()} effort</h4>
        <ol>
{timeline}
        </ol>
        <div class="trace-totals">
          <span>{int(row["tool_calls"])} tool calls</span>
          <span>{tests} test {"run" if tests == 1 else "runs"}</span>
          <span>{int(row["thinking"]):,} thinking tokens</span>
        </div>
      </div>"""


def replace_block(page, name, block):
    start, end = f"<!-- home-{name}:start -->", f"<!-- home-{name}:end -->"
    return page[:page.index(start) + len(start)] + "\n" + block + "\n" + page[page.index(end):]


def render(page):
    route = textwrap.indent(ROUTE.read_text().strip(), "    ")
    page = replace_block(page, "route", route)
    with TRACES.open(newline="") as source:
        runs = {r["effort"]: r for r in csv.DictReader(source)
                if r["model"] == "neon" and r["task"] == TASK}
    block = "\n".join(trace(runs[effort]) for effort in ("low", "extra-high"))
    return replace_block(page, "traces", block)


def render_mountains(page, home):
    """Copy the shared artwork and peak buttons without the homepage controls."""
    for name in ("landscape", "peaks"):
        block = home.split(f"<!-- home-{name}:start -->\n", 1)[1].split(f"\n<!-- home-{name}:end -->", 1)[0]
        page = replace_block(page, name, block)
    return page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if a summit page is not current")
    args = parser.parse_args()
    page = HOME.read_text()
    built = render(page)
    mountains = MOUNTAINS.read_text()
    guide = render_mountains(mountains, built)
    if args.check:
        if built != page or guide != mountains:
            sys.exit("Run python3 scripts/build_home.py to refresh the summit pages")
        print("Summit scenes and trace summaries are current")
        return
    HOME.write_text(built)
    MOUNTAINS.write_text(guide)


if __name__ == "__main__":
    main()
