"""Render the social sharing image, assets/og-image.jpg (2400 by 1260, shown at 1200 by 630).

The V is the home page's steel V without its labels, drawn by forge.js from the Frontier v4 board.
The image carries no counts, so it cannot go stale in words. Needs macOS (sips makes the JPEG),
Google Chrome with a GPU and a network connection for the fonts.
Run with --check (no Chrome needed) to verify that the image matches the current board.
"""

import argparse
import base64
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from build_home import ROOT, V4, shares
from build_steel import shoot

OUT = ROOT / "assets/og-image.jpg"
STAMP = ROOT / "scripts/og-image.sha256"


def page(board):
    logo = base64.b64encode((ROOT / "assets/logo.png").read_bytes()).decode()
    return f"""<!doctype html><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@600&family=IBM+Plex+Sans:wght@500&display=block" rel="stylesheet">
<style>
* {{ margin: 0; box-sizing: border-box; }}
body {{ position: relative; width: 1200px; height: 630px; overflow: hidden; background: #070809; color: #eceff2; font-family: "Chakra Petch"; font-weight: 600; }}
canvas {{ position: absolute; inset: 0; width: 1200px; height: 630px; }}
.brand {{ position: absolute; left: 56px; top: 50px; display: flex; align-items: center; gap: 18px; font-size: 40px; }}
.brand img {{ width: 68px; height: 68px; border-radius: 22%; box-shadow: 0 0 0 1px #ffffff40; }}
h1 {{ position: absolute; left: 56px; bottom: 112px; font-size: 72px; font-weight: 600; line-height: 1; letter-spacing: -0.025em; }}
p {{ position: absolute; left: 56px; bottom: 50px; font: 500 29px/1.2 "IBM Plex Sans"; color: #b9c0c8; }}
</style>
<canvas id="c"></canvas>
<div class="brand"><img src="data:image/png;base64,{logo}">VulcanBench</div>
<h1>Tools for<br>everyone to<br>build evals and<br>run benchmarks.</h1>
<p>Open source, at vulcanbench.com</p>
<script>{(ROOT / "forge.js").read_text()}</script>
<script>var f=VulcanForge(document.getElementById("c"),{{still:true,ratio:2,shares:{json.dumps(shares(board))},frame:function(){{return{{x:-565,y:-14,scale:1.3}}}}}});
f.state.light=[-0.04,0.28];f.paint()</script>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the image was rendered from another board or design")
    args = parser.parse_args()
    source = page(json.loads(V4.read_text()))
    digest = hashlib.sha256(source.encode()).hexdigest()
    if args.check:
        if not STAMP.exists() or STAMP.read_text().strip() != digest:
            sys.exit("assets/og-image.jpg is not current; run python3 scripts/build_og.py")
        print("Sharing image is current")
        return
    with tempfile.TemporaryDirectory() as tmp:
        shot = Path(tmp) / "og.png"
        shoot(source, shot, (1200, 630), 2)
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "84", str(shot), "--out", str(OUT)], check=True, stdout=subprocess.DEVNULL)
    STAMP.write_text(digest + "\n")


if __name__ == "__main__":
    main()
