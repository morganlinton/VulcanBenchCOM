"""The home page links to the tools and reuses published trace measurements."""

import csv
import re
import unittest
from urllib.parse import urlsplit

import build_home as home


class HomeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = home.HOME.read_text()

    def test_trace_examples_are_current(self):
        self.assertEqual(home.render(self.page), self.page)
        self.assertNotIn("Frontier v4 leaderboard", self.page)
        self.assertIn('href="leaderboard.html"', self.page)

    def test_summit_route_is_inline_and_ready_for_motion(self):
        scene = self.page.split('<div class="landscape"', 1)[1].split('</div>', 1)[0]
        self.assertIn('viewBox="0 0 1774 887"', scene)
        for target in ("banner", "emblem", "cloth", "route"):
            self.assertEqual(scene.count(f'id="{target}"'), 1)
        self.assertIn('class="motion-toggle"', self.page)
        self.assertIn('class="light-toggle"', self.page)

    def test_mountain_guide_shares_the_homepage_scene(self):
        guide = home.MOUNTAINS.read_text()
        self.assertEqual(home.render_mountains(guide, self.page), guide)
        self.assertIn('href="behind-the-mountains.html"', self.page)
        self.assertIn('class="tahoe-panel"', self.page)
        self.assertNotIn('class="weather-desk"', self.page)
        for control in ("speed", "bearing", "blizzard", "restore"):
            self.assertEqual(guide.count(f'id="{control}"'), 1)
        post = "blog/05-the-little-details-behind-vulcanbench.html"
        self.assertIn(f'href="{post}"', guide)
        self.assertIn('href="../behind-the-mountains.html"', (home.ROOT / post).read_text())
        self.assertIn(f"<link>https://vulcanbench.com/{post}</link>", (home.ROOT / "feed.xml").read_text())

    def test_peak_labels_match_visible_route_markers(self):
        route = home.ROUTE.read_text()
        peaks = re.findall(r'<button [^>]*class="peak".*?</button>', self.page, re.S)
        self.assertEqual(len(peaks), 4)
        for button, name in zip(peaks, ("Incline Peak", "Relay Peak", "Mount Houghton", "Mount Rose")):
            with self.subTest(peak=name):
                self.assertIn(name, button)
                self.assertRegex(button, r"\d{1,2},\d{3} ft · \d,\d{3} m")
                x, y = re.search(r"--x:(\d+); --y:(\d+)", button).groups()
                self.assertIn(f'<circle cx="{x}" cy="{y}"', route)

    def test_trace_switch_matches_the_two_published_runs(self):
        with home.TRACES.open(newline="") as source:
            runs = [r for r in csv.DictReader(source) if r["model"] == "neon"
                    and r["task"] == "legacy-blendcore-binary-parity"
                    and r["effort"] in ("low", "extra-high")]
        self.assertEqual(len(runs), 2)
        for row in runs:
            view = "view-" + row["effort"]
            self.assertEqual(self.page.count(f'aria-controls="{view}"'), 1)
            self.assertEqual(self.page.count(f'id="{view}"'), 1)
            panel = self.page.split(f'id="{view}"')[1].split("</div>")[0]
            self.assertEqual(row["solved"], "True")
            self.assertIn(f'{row["tool_calls"]} tool calls', panel)
            self.assertIn(f'{int(row["thinking"]):,} thinking tokens', panel)
            for field in ("min_to_inspect", "min_to_edit", "minutes"):
                self.assertIn(f'{float(row[field]):.1f} min', panel)

    def test_quick_start_runs_a_custom_suite(self):
        tools = self.page.split('<section class="tools', 1)[1].split("</section>", 1)[0]
        self.assertIn('href="#start"', tools)
        self.assertNotIn("TASK_CONTRIBUTION.md", self.page)
        self.assertIn("VulcanBench#build-your-own-benchmark", self.page)
        commands = self.page.split('<code id="commands">', 1)[1].split("</code>", 1)[0]
        lines = commands.replace("\\\n", "").splitlines()
        steps = [" ".join(line.split()) for line in lines if line.strip()]
        self.assertEqual(steps, [
            "vulcanbench suite init my-bench",
            "vulcanbench suite new-task my-bench --task fix-slug",
            "vulcanbench suite validate my-bench --task fix-slug --sandbox docker",
            "vulcanbench suite add-task my-bench --task fix-slug",
            "vulcanbench suite freeze my-bench",
            "vulcanbench run --suite my-bench --model mock:synthetic --no-judges",
        ])
        self.assertIn("replay.html", self.page)

    def test_trace_review_follows_the_local_suite(self):
        self.assertIn('href="#trace">Review your traces', self.page)
        guide = self.page.split('id="trace">', 1)[1].split('<details class="published-traces">', 1)[0]
        self.assertIn('vulcanbench replay &lt;run-id&gt;', guide)
        self.assertIn('trace.jsonl', guide)
        for tab, filename in (("replay", "replay.html"), ("patch", "final.patch"), ("score", "summary.json")):
            self.assertIn(f'aria-controls="run-{tab}"', guide)
            panel = guide.split(f'id="run-{tab}"', 1)[1].split("</div>", 1)[0]
            self.assertRegex(panel, r"runs/fix-slug-[a-f0-9]+/" + re.escape(filename))

    def test_trace_analytics_examples(self):
        guide = self.page.split('id="analytics">', 1)[1].split('</section>', 1)[0]
        for target, cmd in (("scan-runs", "traces scan runs/"),
                            ("scan-harbor", "traces scan runs/ jobs/"),
                            ("check-suite", "hamel-test my-bench --runs runs/")):
            self.assertEqual(guide.count(f'aria-controls="{target}"'), 1)
            panel = guide.split(f'id="{target}"', 1)[1].split("</div>", 1)[0]
            self.assertIn(f"vulcanbench {cmd}</code>", panel)

    def test_homepage_links_and_anchors(self):
        for href in re.findall(r'(?:src|href)="([^"]+)"', self.page):
            link = urlsplit(href)
            if link.scheme or link.netloc:
                continue
            target = home.ROOT / link.path if link.path else home.HOME
            self.assertTrue(target.is_file(), href)
            if link.fragment:
                self.assertIn(f'id="{link.fragment}"', target.read_text())

    def test_upcoming_tools_are_labeled(self):
        self.assertIn("Eval Studio &middot; Coming soon", self.page)
        self.assertIn('href="eval-suite-builder.html#waitlist"', self.page)
        self.assertIn("has no results yet", self.page)


if __name__ == "__main__":
    unittest.main()
