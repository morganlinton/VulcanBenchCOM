"""Render the still steel pictures from forge.js: the home page's fallback V and the close-ups in page heads.

Every picture is the same piece of metal as the live V on the home page, at another crop, so the
colors on it are the published Frontier v4 results. Needs Google Chrome with a GPU, and cwebp.
Run with --check (neither needed) to verify that the pictures match forge.js and the board.
"""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from build_home import ROOT, V4, shares

OUT = ROOT / "assets/art"
STAMP = ROOT / "scripts/steel.sha256"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FULL = [0.2, 0.2, 0.2, 0.4, 0.4, 0.4, 1, 1, 1, 1, 1, 1]
# name: (width, height, center x, center y, V units per pixel, light, shares or None for the board's, webp quality)
PICTURES = {
    "v": (1650, 1410, 450, 310, 1100 / 1650, (0.03, 0.28), None, 78),
    "blue": (1500, 900, 415, 640, 0.30, (0.02, 0.24), FULL, 72),
    "teal": (1500, 900, 505, 545, 0.27, (0.15, 0.2), FULL, 72),
    "violet": (1500, 900, 560, 430, 0.27, (0.22, 0.12), FULL, 72),
    "ember": (1500, 900, 640, 290, 0.27, (0.3, 0.05), FULL, 72),
    "gold": (1500, 900, 715, 170, 0.27, (0.36, -0.02), FULL, 72),
    "plum": (1500, 900, 400, 520, 0.30, (0.0, 0.2), FULL, 72),
    "steel": (1500, 900, 250, 260, 0.27, (-0.18, 0.05), FULL, 72),
    "band": (2600, 1000, 560, 400, 0.27, (0.24, 0.1), FULL, 74),
}


def page(name, board):
    w, h, x, y, k, light, share, _ = PICTURES[name]
    return f"""<!doctype html><meta charset="utf-8"><style>body{{margin:0;background:#070809}}canvas{{display:block;width:{w}px;height:{h}px}}</style><body><canvas id="c"></canvas>
<script>{(ROOT / "forge.js").read_text()}</script>
<script>var f=VulcanForge(document.getElementById("c"),{{still:true,ratio:1,shares:{json.dumps(share or shares(board))},frame:function(w,h){{return{{x:{x}-w/2*{k},y:{y}-h/2*{k},scale:{k}}}}}}});
f.state.light={json.dumps(light)};f.paint()</script>"""


def shoot(source, shot, size, scale=1):
    """Save a screenshot of an HTML page. Chrome can hang while shutting down, so wait for a whole PNG, not for Chrome."""
    tmp = Path(tempfile.mkdtemp())
    html = tmp / "page.html"
    html.write_text(source)
    chrome = subprocess.Popen([CHROME, "--headless=new", f"--user-data-dir={tmp}/profile", "--hide-scrollbars", "--use-angle=metal",
                               f"--force-device-scale-factor={scale}", f"--window-size={size[0]},{size[1]}", "--timeout=6000",
                               f"--screenshot={shot}", html.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.monotonic() + 60
    try:
        while not (shot.exists() and shot.read_bytes().endswith(b"IEND\xaeB`\x82")):
            if time.monotonic() > deadline:
                sys.exit("Chrome did not write the image within 60 seconds")
            time.sleep(0.2)
    finally:
        chrome.kill()
        chrome.wait()
        shutil.rmtree(tmp, ignore_errors=True)


def digest(board):
    return hashlib.sha256("".join(page(name, board) + str(spec[-1]) for name, spec in PICTURES.items()).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help="render only these pictures (the check still covers all of them)")
    parser.add_argument("--check", action="store_true", help="fail if the pictures were rendered from another forge.js or board")
    args = parser.parse_args()
    board = json.loads(V4.read_text())
    if args.check:
        missing = [name for name in PICTURES if not (OUT / f"steel-{name}.webp").exists()]
        if missing or not STAMP.exists() or STAMP.read_text().strip() != digest(board):
            sys.exit("the steel pictures are not current; run python3 scripts/build_steel.py")
        print("Steel pictures are current")
        return
    if not shutil.which("cwebp"):
        sys.exit("cwebp is needed (brew install webp)")
    OUT.mkdir(parents=True, exist_ok=True)

    def one(name):
        w, h, *_, quality = PICTURES[name]
        with tempfile.TemporaryDirectory() as tmp:
            shot = Path(tmp) / "shot.png"
            shoot(page(name, board), shot, (w, h))
            subprocess.run(["cwebp", "-quiet", "-q", str(quality), "-m", "6", str(shot), "-o", str(OUT / f"steel-{name}.webp")], check=True)

    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, args.names or PICTURES))
    if not args.names:
        STAMP.write_text(digest(board) + "\n")


if __name__ == "__main__":
    main()
