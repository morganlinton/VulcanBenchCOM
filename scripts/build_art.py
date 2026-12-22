"""Draw the nested-chevron artwork used in page heads, one file per page color.

The shape is the home page's V chart (six chevrons, two arms each) without its data, so it
never uses the chart's blue, ember or other language colors on gold. "mono" sits on lab colors.
Run it again only when a color below changes; the SVG files are committed.
"""

from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets/art"
# page color: (light tone, dark tone, accent, second accent)
HUES = {
    "gold": ("#ffd766", "#eda90f", "#ffffff", "#fff0c2"),
    "blue": ("#3f79f3", "#1346b5", "#ffc42e", "#9ad7ff"),
    "teal": ("#17949a", "#005a5f", "#ffc42e", "#94e6d4"),
    "violet": ("#8052dc", "#4c209c", "#ffc42e", "#ff9cc2"),
    "ember": ("#ea5a34", "#a62705", "#ffc42e", "#ffb8a3"),
    "rose": ("#e04a7e", "#970d3e", "#ffc42e", "#ffb3cf"),
    "plum": ("#4b2670", "#1f0a30", "#ffc42e", "#b79ae6"),
    "mono": ("#ffffff38", "#0000002b", "#ffffff", "#ffffff8c"),
}
# which tone each arm takes, outermost chevron first: (left arm, right arm)
PATTERN = [(0, 1), (2, 0), (1, 0), (0, 3), (1, 1), (3, 0)]
BAR, GAP, HALF = 60, 9, 450


def arm(k, right=False):
    """One arm of chevron k as polygon points; the two arms meet on the center line."""
    x = k * (BAR + GAP)
    points = [(x, 0), (x + BAR, 0), (HALF, (HALF - x - BAR) * 3 ** 0.5), (HALF, (HALF - x) * 3 ** 0.5)]
    return " ".join(f"{(2 * HALF - px) if right else px:.0f},{py:.0f}" for px, py in points)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, tones in HUES.items():
        arms = "".join(f'<polygon fill="{tones[t]}" points="{arm(k, side == 1)}"/>' for k, pair in enumerate(PATTERN) for side, t in enumerate(pair))
        (OUT / f"chevrons-{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 780">{arms}</svg>\n')


if __name__ == "__main__":
    main()
