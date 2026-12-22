"""Render the 2x social image with local assets, Chrome and macOS sips.

Run with --check to verify the source assets and output without Chrome.
"""

import argparse
import base64
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

from build_home import ROOT

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT = ROOT / "assets/og-image.jpg"
STAMP = ROOT / "scripts/og-image.sha256"


def asset(path, mime):
    encoded = base64.b64encode((ROOT / "assets" / path).read_bytes()).decode()
    return f"data:{mime};base64,{encoded}"


def page():
    return f"""<!doctype html><meta charset="utf-8">
<style>
@font-face {{ font-family: Inter; src: url("{asset("fonts/inter.woff2", "font/woff2")}"); font-weight: 100 900; }}
* {{ margin: 0; }}
body {{ color: #161615; font-family: Inter; overflow: hidden; padding: 56px; }}
.art {{ position: absolute; right: 0; bottom: 0; width: 980px; z-index: -1; mask-image: linear-gradient(to right, transparent 12%, black 48%); }}
.art + .art {{ mask-image: linear-gradient(to right, transparent 41%, black 56%); }}
.brand {{ display: flex; align-items: center; gap: 14px; font-size: 40px; font-weight: 720; letter-spacing: -.055em; }}
.brand img {{ width: 58px; }}
h1 {{ margin-top: 96px; font-size: 78px; font-weight: 660; line-height: 1.02; letter-spacing: -.057em; }}
span {{ color: #fb5019; }}
p {{ margin-top: 38px; font-weight: 500; font-size: 25px; color: #4b4c4e; letter-spacing: -.025em; }}
</style>
<img class="art" src="{asset("art/summit.webp", "image/webp")}">
<img class="art" src="{asset("art/route.svg", "image/svg+xml")}">
<div class="brand"><img src="{asset("mark.svg", "image/svg+xml")}">VulcanBench</div>
<h1>Build your own<br>AI benchmarks<span>.</span></h1>
<p>Open source at vulcanbench.com</p>
"""


def digest(source):
    return hashlib.sha256(source.encode() + OUT.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the sharing image is stale")
    args = parser.parse_args()
    source = page()
    if args.check:
        if not OUT.exists() or not STAMP.exists() or STAMP.read_text().strip() != digest(source):
            sys.exit("assets/og-image.jpg is not current; run python3 scripts/build_og.py")
        print("Sharing image is current")
        return
    with tempfile.TemporaryDirectory() as tmp:
        shot = Path(tmp) / "og.png"
        html = Path(tmp) / "page.html"
        html.write_text(source)
        subprocess.run([CHROME, "--headless", f"--user-data-dir={tmp}/profile", "--hide-scrollbars",
                        "--window-size=1200,630", "--force-device-scale-factor=2", "--virtual-time-budget=1000",
                        f"--screenshot={shot}", html.as_uri()], check=True, timeout=30)
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "84", str(shot), "--out", str(OUT)], check=True, stdout=subprocess.DEVNULL)
    STAMP.write_text(digest(source) + "\n")


if __name__ == "__main__":
    main()
