"""The Frontier v5 board page and its data: the solved headline, no item ids, the draft guard, no speed and no Code quality panel."""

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

    def test_data_carries_no_unit_or_check_counts(self):
        # decision R33: the score is environments fully solved and nothing else
        text = board.OUT.read_text().lower()
        for word in ("unit", "checks_passed", "checks_total", "items_done", "items_total", '"kinds"', '"rate"', "reliab"):
            self.assertNotIn(word, text)
        for row in self.data["rows"]:
            self.assertFalse(set(row) & board.UNIT_ROW)
            for run in row["runs"]:
                self.assertFalse(set(run) & board.UNIT_RUN)
        self.refused(lambda b: b["rows"][0].update(rate=0.9), "unexpected keys")
        self.refused(lambda b: b["rows"][0]["runs"][0].update(units_done=200), "unexpected keys")
        self.refused(lambda b: b["rows"][0]["tiers"]["smaller"].update(done=100), "unexpected keys")
        self.refused(lambda b: b["cells"][0].update(checks_passed=1), "unexpected keys")
        self.refused(lambda b: b["cells"][0].update(solved=not b["cells"][0]["solved"]), "add up")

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

    def refused(self, change, message=None):
        bad = json.loads(json.dumps(self.data))
        change(bad)
        if message:
            with self.assertRaisesRegex(board.BoardError, message):
                board.validate(bad)
        else:
            with self.assertRaises(board.BoardError):
                board.validate(bad)

    def test_validate_checks_the_solved_headline(self):
        multi = next(i for i, r in enumerate(self.data["rows"]) if r["n_runs"] > 1)

        def row(b):
            return b["rows"][multi]

        def one_run(b):
            r = row(b)
            r["runs"] = r["runs"][:1]
            r["n_runs"], r["provisional"] = 1, True
            r["solved_per_run"] = r["solved_per_run"][:1]
            r["envs_solved_mean"] = r["solved_per_run"][0]
            r["solved_rate"] = round(r["envs_solved_mean"] / r["envs_total"], 4)
            r["solved_rate_se"] = 0.05  # one run: must be null

        for field in board.SOLVED_ROW:
            self.refused(lambda b, f=field: row(b).pop(f), "missing")
        self.refused(lambda b: row(b)["runs"][0].pop("envs_solved"))
        self.refused(lambda b: row(b)["tiers"]["smaller"].pop("solved_per_run"), "missing")
        self.refused(lambda b: row(b).update(envs_total=13))
        self.refused(lambda b: row(b).update(envs_solved_mean=12.5), "envs_solved_mean")
        self.refused(lambda b: row(b).update(envs_solved_mean="5.5"), "envs_solved_mean")
        self.refused(lambda b: row(b).update(solved_rate=1.2), "solved_rate")
        self.refused(lambda b: row(b).update(solved_rate_se=None), "solved_rate_se")
        self.refused(one_run, "solved_rate_se")
        self.refused(lambda b: row(b)["solved_per_run"].append(0), "one count per run")
        self.refused(lambda b: row(b)["solved_per_run"].__setitem__(0, True))
        self.refused(lambda b: row(b).update(envs_solved_all_runs=row(b)["envs_solved_all_runs"] + 1))
        self.refused(lambda b: row(b)["solved_envs"].update({"not-an-environment": 1}), "unexpected keys")
        self.refused(lambda b: row(b)["tiers"]["larger"].update(solved_total=7), "solved_total")
        self.refused(lambda b: row(b)["languages"]["c"].update(solved_per_run=[3] * row(b)["n_runs"]))

    def test_draft_guard(self):
        # noindex exactly while the data is a draft; the banner and its note come from the data
        self.assertEqual('<meta name="robots" content="noindex">' in self.page, self.data["draft"])
        self.assertIn('id="v5draft"', self.page)
        self.assertIn("data.draft", self.js)
        self.assertIn("draft_note", self.js)
        if self.data["draft"]:
            self.assertTrue(self.data.get("draft_note"))

    def test_page_shows_what_plan_v6_section_5_asks(self):
        for needle in ("solved_rate", "solved_rate_se", "envs_solved_mean", "solved_per_run", "envs_solved_all_runs",
                       "solved_envs", "envs_solved", "solved_total", "tokens_input", "tokens_output",
                       "cost_per_run_usd", "provisional", "tiers", "languages", "cells", "agent_version", "budget_min",
                       "in progress", "paretoSvg", "Solved in every run"):
            self.assertIn(needle, self.js)
        self.assertNotIn("minutes per", self.js.lower())  # no speed column
        self.assertNotIn("agent_minutes", self.js)
        # the score is environments fully solved and the only measure (R33)
        self.assertIn("<th>Score</th>", self.js)
        for gone in ("Units done", "units_done", "checks_passed", "Checks passed", "r.rate", "reliable_done", "kinds("):
            self.assertNotIn(gone, self.js)
        text = html.unescape(self.page)
        self.assertNotIn("units", text.lower())
        for needle in ("Score: environments fully solved.", "no partial credit", "Terminal-Bench", "Twelve environments.", "30 minutes per environment.", "Three runs per model", "held-out checks",
                       "Tamper scan.", "Guards.", "Four environments at the ceiling.", "Release 2.1.1.",
                       "No speed column", "No Code quality panel at launch"):
            self.assertIn(needle, text)
        for env in board.CEILING:
            self.assertIn(f'<span class="mono">{env}</span>', self.page)
        self.assertEqual(len(board.CEILING), 4)
        self.assertIn("plural(ceiling.length", self.js)  # the legend counts the ceiling list, not a fixed word
        # release 2.1 (R30) replaced four environments; the page names each old and new one
        for old, new in (("cpp-smaller-reflect-cpp", "cpp-smaller-ada"), ("c-larger-curl", "c-larger-postgres"),
                         ("python-larger-django", "python-larger-sqlalchemy"), ("rust-smaller-taffy", "rust-smaller-taffy-bugs")):
            self.assertNotIn(old, board.ENVIRONMENTS)
            self.assertIn(new, board.ENVIRONMENTS)
            self.assertIn(f'<span class="mono">{old}</span> to <span class="mono">{new}</span>', self.page)
        self.assertIn('href="methodology.html#frontier-v5"', self.page)  # the board's Methodology link lands on the v5 section
        method = (ROOT / "methodology.html").read_text()
        self.assertIn('<section id="frontier-v5">', method)
        scoring = method[method.index('<section id="v5-scoring">'):method.index('<section id="v5-integrity">')]
        self.assertIn("One score: environments fully solved.", scoring)
        self.assertNotIn("units", scoring.lower())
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
        self.assertIn("Archived 2026-12-05 when the Frontier v5 board launched; Frontier v4 runs only on request.", v4)
        self.assertIn('<a href="leaderboard-v5.html">See the Frontier v5 leaderboard', v4)
        self.assertIn('<a href="leaderboard.html">Frontier v4 leaderboard</a> was archived on 2026-12-05', self.page)
        for page in ROOT.rglob("*.html"):
            if ".git" in page.parts or page.is_relative_to(ROOT / "build-offs" / "play"):
                continue
            for nav in re.findall(r'<nav class="(?:nav|fnav)"[^>]*>(.*?)</nav>', page.read_text(), re.S):
                self.assertNotRegex(nav, r'href="(\.\./|/)?leaderboard\.html"', page)  # the entry point is the Frontier v5 board


if __name__ == "__main__":
    unittest.main()
