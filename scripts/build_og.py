"""Render the social sharing image, assets/og-image.png (2400 by 1260, shown at 1200 by 630).

The V is the home page's chart without its labels: an arm is colored when any run on the
Frontier v5 board solved that repository. The image carries no counts, so it cannot go stale
in words. Needs Google Chrome and a network connection for the fonts.
Run with --check (no Chrome needed) to verify that the image matches the current board.
"""

import argparse
import base64
import hashlib
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from build_art import arm
from build_home import LANGS, ROOT, V5

OUT = ROOT / "assets/og-image.png"
STAMP = ROOT / "scripts/og-image.sha256"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# the same six language colors as style.css
COLORS = {"c": "#1b5be0", "cpp": "#6531c4", "java": "#c91a57", "javascript": "#d2380f", "python": "#00757b", "rust": "#2e1145"}
OPEN = "#ecc566"


def page(board):
    if board["draft"]:
        raise SystemExit("frontier-v5-board.json is draft data; the sharing image shows published results only")
    solved = {(board["environments"][c["task"]]["tier"], board["environments"][c["task"]]["language"]) for c in board["cells"] if c["solved"]}
    arms = "".join(f'<polygon fill="{COLORS[key] if (tier, key) in solved else OPEN}" points="{arm(k, tier == "larger")}"/>'
                   for tier in ("smaller", "larger") for k, (key, _, _) in enumerate(LANGS))
    logo = base64.b64encode((ROOT / "assets/logo.png").read_bytes()).decode()
    return f"""<!doctype html><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@600&family=IBM+Plex+Sans:wght@500&display=block" rel="stylesheet">
<style>
* {{ margin: 0; box-sizing: border-box; }}
body {{ position: relative; width: 1200px; height: 630px; overflow: hidden; background: #fbdd8e; color: #1a0a24; font-family: "Chakra Petch"; font-weight: 600; }}
.v {{ position: absolute; top: 0; right: 28px; width: 640px; }}
.brand {{ position: absolute; left: 60px; top: 56px; display: flex; align-items: center; gap: 18px; font-size: 40px; }}
.brand img {{ width: 68px; height: 68px; border-radius: 22%; }}
h1 {{ position: absolute; left: 60px; bottom: 122px; font-size: 76px; font-weight: 600; line-height: 1; letter-spacing: -0.02em; }}
p {{ position: absolute; left: 60px; bottom: 54px; font: 500 30px/1.2 "IBM Plex Sans"; }}
</style>
<svg class="v" viewBox="0 0 900 780">{arms}</svg>
<div class="brand"><img src="data:image/png;base64,{logo}">VulcanBench</div>
<h1>Tools for<br>everyone to<br>build evals and<br>run benchmarks.</h1>
<p>Open source, at vulcanbench.com</p>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the image was rendered from another board or design")
    args = parser.parse_args()
    source = page(json.loads(V5.read_text()))
    digest = hashlib.sha256(source.encode()).hexdigest()
    if args.check:
        if not STAMP.exists() or STAMP.read_text().strip() != digest:
            sys.exit("assets/og-image.png is not current; run python3 scripts/build_og.py")
        print("Sharing image is current")
        return
    with tempfile.TemporaryDirectory() as tmp:
        html = Path(tmp) / "og.html"
        html.write_text(source)
        shot = Path(tmp) / "og.png"
        chrome = subprocess.Popen([CHROME, "--headless=new", f"--user-data-dir={tmp}/profile", "--hide-scrollbars", "--force-device-scale-factor=2",
                                   "--window-size=1200,630", "--virtual-time-budget=8000", f"--screenshot={shot}", html.as_uri()],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Chrome can hang while shutting down after it has saved the image, so wait for a whole PNG, not for Chrome
        deadline = time.monotonic() + 60
        while not (shot.exists() and shot.read_bytes().endswith(b"IEND\xaeB`\x82")):
            if time.monotonic() > deadline:
                chrome.kill()
                sys.exit("Chrome did not write the image within 60 seconds")
            time.sleep(0.2)
        chrome.terminate()
        chrome.wait()
        OUT.write_bytes(shot.read_bytes())
    STAMP.write_text(digest + "\n")


if __name__ == "__main__":
    main()
