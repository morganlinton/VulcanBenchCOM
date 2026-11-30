"""The Frontier v5 board page and its data: no item ids, the draft guard, no speed and no Code quality panel."""

import html
import json
import re
import unittest

import build_frontier_v5_board as board
from check_benchmark_index import ROOT


class FrontierV5BoardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(board.OUT.read_text())
        cls.page = board.PAGE.read_text()
        cls.js = (ROOT / "leaderboard-v5.js").read_text()

    def test_data_is_valid_and_carries_no_item_ids(self):
        board.validate(self.data)
        text = board.OUT.read_text()
        self.assertNotIn("_done_items", text)
        self.assertNotIn("agent_minutes", text)  # no wall-clock speed on the board
        self.assertNotIn("/Users/", text)
        self.assertEqual(self.data["grid"], board.GRID_PATH)
        for cell in self.data["cells"]:
            self.assertIn(cell["task"], board.ENVIRONMENTS)

    def test_validate_refuses_unknown_keys_and_bad_rows(self):
        bad = json.loads(json.dumps(self.data))
        bad["rows"][0]["items_done_ids"] = ["x"]
        with self.assertRaises(board.BoardError):
            board.validate(bad)
        bad = json.loads(json.dumps(self.data))
        bad["cells"][0]["item"] = "x"
        with self.assertRaises(board.BoardError):
            board.validate(bad)
        bad = json.loads(json.dumps(self.data))
        one = next(r for r in bad["rows"] if r["n_runs"] > 1)
        one["provisional"] = not one["provisional"]
        with self.assertRaises(board.BoardError):
            board.validate(bad)
        bad = json.loads(json.dumps(self.data))
        bad["notes"].append("a" + chr(0x2014) + "b")
        with self.assertRaises(board.BoardError):
            board.validate(bad)

    def test_draft_guard(self):
        # noindex exactly while the data is a draft; the banner and its note come from the data
        self.assertEqual('<meta name="robots" content="noindex">' in self.page, self.data["draft"])
        self.assertIn('id="v5draft"', self.page)
        self.assertIn("data.draft", self.js)
        self.assertIn("draft_note", self.js)
        if self.data["draft"]:
            self.assertTrue(self.data.get("draft_note"))

    def test_page_shows_what_plan_v6_section_5_asks(self):
        for needle in ("rate_se", "run_scores", "reliable_done", "checks_passed_mean", "tokens_input", "tokens_output",
                       "cost_per_run_usd", "provisional", "tiers", "languages", "kinds", "cells", "agent_version", "budget_min",
                       "in progress", "not ranks"):
            self.assertIn(needle, self.js)
        self.assertNotIn("minutes per", self.js.lower())  # no speed column
        self.assertNotIn("agent_minutes", self.js)
        text = html.unescape(self.page)
        for needle in ("Twelve environments.", "30 minutes per environment.", "Three runs per model", "held-out checks",
                       "Tamper scan.", "Guard charge.", "Seven environments at the ceiling.", "Release 2.0.1.",
                       "No speed column", "No Code quality panel at launch"):
            self.assertIn(needle, text)
        for env in board.CEILING:
            self.assertIn(f'<span class="mono">{env}</span>', self.page)
        self.assertIn('href="methodology.html#frontier-v5"', self.page)  # the board's Methodology link lands on the v5 section
        method = (ROOT / "methodology.html").read_text()
        self.assertIn('<section id="frontier-v5">', method)
        self.assertIn('id="frontier-v4-method"', method)  # Frontier v4's method stays on the page, marked archived
        self.assertIn('<script src="leaderboard-v5.js?v=', self.page)

    def test_page_writing(self):
        for text in (self.page, self.js, board.OUT.read_text()):
            unescaped = html.unescape(text)
            self.assertNotIn(chr(0x2014), unescaped)
            self.assertNotIn(chr(0x2013), unescaped)
        self.assertRegex(self.page, r'<a href="leaderboard(-v5)?\.html" class="active">Leaderboard</a>')
        self.assertEqual(len(re.findall(r"<h1>", self.page)), 1)

    def test_frontier_v4_board_is_archived_and_reachable(self):
        v4 = (ROOT / "leaderboard.html").read_text()
        self.assertIn("Archived 2026-12-02 when the Frontier v5 board launched; Frontier v4 runs only on request.", v4)
        self.assertIn('<a href="leaderboard-v5.html">See the Frontier v5 leaderboard', v4)
        self.assertIn('<a href="leaderboard.html">Frontier v4 leaderboard</a> was archived on 2026-12-02', self.page)
        for page in ROOT.rglob("*.html"):
            if ".git" in page.parts or page.is_relative_to(ROOT / "build-offs" / "play"):
                continue
            for nav in re.findall(r'<nav class="(?:nav|fnav)"[^>]*>(.*?)</nav>', page.read_text(), re.S):
                self.assertNotRegex(nav, r'href="(\.\./|/)?leaderboard\.html"', page)  # the entry point is the Frontier v5 board


if __name__ == "__main__":
    unittest.main()
