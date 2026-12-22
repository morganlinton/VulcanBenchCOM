"""Build the local site search catalog from public page titles and report metadata."""

import argparse
import csv
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "assets/search.json"
SECTIONS = {"benchmarks": "Report", "models": "Model", "blog": "Blog", "build-offs": "Build-off"}
SHORTCUTS = [
    ("index.html#start", "Build and run your first suite", "quick start CLI setup benchmark custom tasks run evals"),
    ("index.html#trace", "Review your own traces", "replay patch scores trace.jsonl"),
    ("index.html#analytics", "Analyze traces and check your benchmark", "trace analytics Harbor Terminal-Bench Hamel Test scan failures"),
    ("leaderboard.html", "Frontier v4 leaderboard", "pareto chart scores cost time tokens"),
    ("eval-suite-builder.html#waitlist", "Join the Eval Studio waitlist", "eval suite builder coming soon"),
]


def catalog():
    rows = [dict(path=p, title=t, kind="Shortcut", tags=k) for p, t, k in SHORTCUTS]
    tags = {
        "behind-the-mountains.html": {"Lake Tahoe", "Mount Rose", "weather", "snow", "wind", "dusk"},
        "blog/05-the-little-details-behind-vulcanbench.html": {"Lake Tahoe", "homepage", "mountains"},
    }
    with (ROOT / "assets/data/swe-v4-board.csv").open(newline="") as source:
        for entry in csv.DictReader(source):
            tags.setdefault(entry["report"], set()).update([entry["lab"], entry["harness"], entry["model"]])
    for folder in ["", *SECTIONS]:
        for page in sorted((ROOT / folder).glob("*.html")):
            path = page.relative_to(ROOT).as_posix()
            if path == "404.html" or any(row["path"] == path for row in rows):
                continue
            raw = re.search(r"<title>(.*?)</title>", page.read_text(), re.S)[1]
            title = html.unescape(raw.split("|")[0].strip())
            if path == "index.html":
                title = "VulcanBench home"
            kind = SECTIONS.get(folder, "Page")
            if path.startswith("benchmarks/swe-v4"):
                kind = "Frontier v4"
            rows.append(dict(path=path, title=title, kind=kind, tags=" ".join(sorted(tags.get(path, [])))))
    return rows


def build():
    return "[\n" + ",\n".join(json.dumps(row, ensure_ascii=False) for row in catalog()) + "\n]\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        if CATALOG.read_text() != build():
            raise SystemExit("Run python3 scripts/build_search.py to update the search catalog")
    else:
        CATALOG.write_text(build())
