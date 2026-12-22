"""Regression checks for publication copy and the writing guard."""

import json
import re
import unittest

from check_benchmark_index import ROOT
from check_writing import forbidden


class PublicationTests(unittest.TestCase):
    def test_writing_guard(self):
        for text in (chr(0x2013), chr(0x2014), "&" + "mdash;", "&#" + "8211;"):
            self.assertTrue(forbidden(text))
        self.assertFalse(forbidden("33% Code quality: low to max."))

    def test_current_site_claims(self):
        home = (ROOT / "index.html").read_text()
        self.assertNotIn("No model judges another model", home)
        self.assertNotIn("Memorization cannot help", home)
        self.assertIn("benchmarks/swe-v4-astra-fable51-v34.html", (ROOT / "benchmarks.html").read_text())
        self.assertNotIn("benchmarks/swe-v4-astra-fable51.html", home)
        self.assertNotIn("new eval suite is built", (ROOT / "leaderboard.html").read_text())

    def test_site_branding(self):
        for page in ROOT.rglob("*.html"):
            if {".git", "node_modules"} & set(page.parts) or page.is_relative_to(ROOT / "build-offs" / "play"):
                continue
            with self.subTest(page=page):
                text = page.read_text()
                masthead, footer = text.split("<footer>", 1)
                for section in (masthead, footer):
                    self.assertRegex(section, r'<img class="mark" src="(?:\.\./|/)?assets/mark\.svg"')
                self.assertNotIn("assets/logo.png", text)
                self.assertIn('<span class="tag">Made with ❤️ in Lake Tahoe</span>', footer)

    def test_every_page_links_the_eval_suite_builder(self):
        # The masthead nav is copied into every page; the old For teams page is gone and only vercel.json may name it.
        for page in ROOT.rglob("*.html"):
            if ".git" in page.parts or "node_modules" in page.parts:
                continue
            if page.is_relative_to(ROOT / "build-offs" / "play"):
                continue  # a playable build-off entry is a generated app, not a site page with a masthead
            text = page.read_text()
            self.assertNotIn("benchmark-your-stack", text, page)
            self.assertNotIn("For teams", text, page)
            self.assertRegex(text, r'href="(\.\./|/)?eval-suite-builder\.html"[^>]*>Eval Studio</a>', page)
        self.assertIn("benchmark-your-stack", (ROOT / "vercel.json").read_text())

    def test_eval_suite_builder_page_posts_to_the_waitlist_function(self):
        page = (ROOT / "eval-suite-builder.html").read_text()
        self.assertIn('action="/api/waitlist"', page)
        self.assertIn('name="email"', page)
        self.assertIn("VulcanBench Frontier v4", page)
        self.assertNotIn("SWE v4", page)
        function = (ROOT / "api" / "waitlist.js").read_text()
        self.assertIn("BLOB_READ_WRITE_TOKEN", function)
        self.assertIn('access: "private"', function)
        self.assertIn("SLACK_WAITLIST_WEBHOOK", function)

    def test_frontier_v5_is_only_announced(self):
        # Frontier v5 is off the site until it is ready: no board, data, method or scores, only that it is coming.
        for gone in ("leaderboard-v5.html", "leaderboard-v5.js", "frontier-v5-board.json", "blog/04-building-frontier-v5.html"):
            self.assertFalse((ROOT / gone).exists(), gone)
        redirects = {r["source"]: r["destination"] for r in json.loads((ROOT / "vercel.json").read_text())["redirects"]}
        self.assertEqual(redirects["/leaderboard-v5.html"], "/leaderboard.html")
        self.assertEqual(redirects["/blog/04-building-frontier-v5.html"], "/blog.html")
        for page in [*ROOT.rglob("*.html"), ROOT / "llms.txt", ROOT / "feed.xml", ROOT / "sitemap.xml"]:
            if {".git", "node_modules"} & set(page.parts) or page.is_relative_to(ROOT / "build-offs" / "play"):
                continue
            text = page.read_text()
            for word in ("leaderboard-v5", "building-frontier-v5", "environments fully solved"):
                self.assertNotIn(word, text, page)

    def test_home_lists_the_five_newest_reports(self):
        # The home page shows the five newest Benchmarks entries, newest first; Benchmarks carries every report.
        home = (ROOT / "index.html").read_text()
        index = (ROOT / "benchmarks.html").read_text()
        newest = re.findall(r'<h3 id="[^"]+"><a href="(benchmarks/[^"]+)"', index)[:5]
        self.assertEqual(re.findall(r'<a class="report-row[^"]*" href="(benchmarks/[^"]+)"', home), newest)

    def test_blog_lists_every_post_newest_first(self):
        # The Reports section moved into the blog: its two reports keep their dates and sit in date order with the posts.
        index = (ROOT / "blog.html").read_text()
        rows = re.findall(r'<a class="report-row[^"]*" href="(blog/[^"]+)">.*?<div class="meta">(\d{4}-\d{2}-\d{2}) ', index, re.S)
        self.assertEqual(sorted(href for href, _ in rows), sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "blog").glob("*.html")))
        dates = [date for _, date in rows]
        self.assertEqual(dates, sorted(dates, reverse=True))
        for href, date in rows:
            self.assertIn(f"{date} &middot; Morgan Linton", (ROOT / href).read_text(), href)

    def test_reports_section_redirects_to_the_blog(self):
        self.assertFalse((ROOT / "reports.html").exists())
        self.assertEqual(list((ROOT / "reports").glob("*.html")), [])
        redirects = {r["source"]: r["destination"] for r in json.loads((ROOT / "vercel.json").read_text())["redirects"]}
        self.assertEqual(redirects["/reports.html"], "/blog.html")
        for old, new in (("01-how-claude-fable-5-2-thinks", "report-01-how-claude-fable-5-2-thinks"), ("02-how-gemini-4-neon-thinks", "report-02-how-gemini-4-neon-thinks")):
            self.assertEqual(redirects[f"/reports/{old}.html"], f"/blog/{new}.html")
            self.assertTrue((ROOT / "blog" / f"{new}.html").is_file())
        for page in ROOT.rglob("*.html"):
            if {".git", "node_modules"} & set(page.parts) or page.is_relative_to(ROOT / "build-offs" / "play"):
                continue
            self.assertNotRegex(page.read_text(), r'href="[^"]*reports(\.html|/0)', page)


if __name__ == "__main__":
    unittest.main()
