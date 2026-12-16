"""Stdlib checks for the Amazon Ergo bundle (v3.35), its report page, its card, its model page and the site links to them."""

import csv
import hashlib
import json
import re
import statistics
import unittest
from pathlib import Path

from check_benchmark_index import IndexParser
from test_swe_v4_v324 import links_resolve, plain

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "assets/data/swe-v4-amazon-ergo-v335"
PAGE = ROOT / "benchmarks/swe-v4-amazon-ergo-v335.html"
MODEL_PAGE = ROOT / "models/amazon-ergo.html"
URL = "https://vulcanbench.com/benchmarks/swe-v4-amazon-ergo-v335.html"
MODEL_URL = "https://vulcanbench.com/models/amazon-ergo.html"
PANELS = ("sol", "grok")
PLACEHOLDER = "{{" + "TBD:"  # spelled in two parts so this line does not count itself
ENTITIES = ("&" + "mdash;", "&" + "ndash;")  # spelled in parts so this file carries no dash entity
RUNS, JUDGED = 23, 19
NOT_JUDGED = {"legacy-depotcore-binary-parity": "request_cap", "legacy-granarycore-binary-parity": "request_cap",
              "legacy-paddockcore-binary-parity": "request_cap", "legacy-cellarcore-binary-parity": "no_source_change"}
# The harness card table (docs/results/swe-v4-amazon-ergo-2026-12/ergo-vs-frontier.csv), Ergo's row to four places:
# combined, its standard error, unjudged as 0, Code quality, minutes and credits per task.
CARD = (85.1090, 2.8225, 70.3075, 77.8650, 26.4706, 71.1868)
# Copied byte for byte from the harness (docs/results/swe-v4-amazon-ergo-2026-12/ergo-vs-frontier.png, 2400x1350), shown at 1600x900.
CARD_PNG = ("swe-v4-amazon-ergo-v335.png", "d9370c8b71c0d4825939f3ceaa6e5d43d299c923db432f51f3761c3a873f9fbf", 2400, 1350)
# Each lab's best column on the card and the page, from the published board.
COMPARATORS = (("Fable 5.2", "max", "Claude Fable 5.2", "claude-fable-52"), ("Grok 4.7", "extra-high", "Grok 4.7", "grok-47"),
               ("GPT-6.2 Astra", "max", "GPT-6.2 Astra", "gpt-62-astra"), ("Gemini 4 Neon", "high", "Gemini 4 Neon", "gemini-4-neon"))
TOUCHED = ("benchmarks/swe-v4-amazon-ergo-v335.html", "models/amazon-ergo.html", "benchmarks.html", "index.html", "feed.xml", "llms.txt",
           "leaderboard.html", "README.md", "assets/data/README.md", "assets/data/swe-v4-amazon-ergo-v335/README.md",
           "assets/data/swe-v4-amazon-ergo-v335/REPRODUCING.md", "scripts/test_swe_v4_board.py", "scripts/test_swe_v4_v335.py")


def code_quality(reviewed, intent):
    return reviewed if intent is None else (0.24 * reviewed + 0.09 * intent) / 0.33


def combined(r, cq, weight=0.33):
    other = (0.5 - weight) / 2
    return 100 * (.5 * r["functional"] + other * r["automated_quality"] + other * r["security"] + weight * cq / 100)


def mean_se(values):
    return statistics.mean(values), statistics.stdev(values) / len(values) ** .5


def board_rows():
    with (ROOT / "assets/data/swe-v4-board.csv").open(newline="") as source:
        return {(r["model"], r["effort"]): r for r in csv.DictReader(source)}


class ErgoBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = json.loads((DATA / "runs.json").read_text())
        cls.rows = cls.runs["rows"]
        cls.judged = [r for r in cls.rows if r["status"] == "judged"]
        cls.group = json.loads((DATA / "groups.json").read_text())[0]
        cls.calibration = json.loads((DATA / "calibration.json").read_text())
        cls.protocols = json.loads((DATA / "judge-protocols.json").read_text())
        cls.econ = json.loads((DATA / "economics.json").read_text())

    def test_every_run_recomputes(self):
        self.assertEqual(len(self.rows), RUNS)
        self.assertEqual(len({r["task"] for r in self.rows}), RUNS)
        self.assertEqual((self.runs["published"], self.runs["not_judged"], self.runs["timeouts"]), (JUDGED, {"request_cap": 3, "no_source_change": 1}, 0))
        self.assertEqual({r["task"]: r["status"] for r in self.rows if r["status"] != "judged"}, NOT_JUDGED)
        for r in self.rows:
            self.assertEqual((r["model"], r["effort"]), ("ergo", "default"))
            self.assertLess(r["duration_s"], 10800)
            self.assertEqual(r["integrity_audit"], {"web": "no_web", "benchmark_data_paths": 0, "answer_key_paths": 0, "contaminated": False})
            self.assertEqual((r["solver_cli_version"], r["requested_model"], r["model_identity"]), ("Kiro CLI 3.8.1", "amazon-ergo", "harness-recorded"))
            self.assertEqual((r["requested_effort"], r["kiro_effort_recorded"]), (None, None))  # no --effort flag, and Kiro recorded none
            self.assertEqual(r["source_tag"], "bench/2026-12-03-amazon-ergo-frontier-v4-default")
            self.assertEqual((r["raw_tokens"], r["token_usage"], r["estimated_usd"]), (None, None, None))  # unavailable, never 0
            self.assertGreater(r["kiro_credits"], 0)
            self.assertLessEqual(r["model_requests"], 300)
            if r["status"] == "judged":
                self.assertTrue(r["finished"])
                self.assertEqual((r["judged"], r["judged_under"], r["scored_panels"], r["kiro_stop_reason"]),
                                 ("published", "code-quality-maintenance-v3.35", list(PANELS), "end_turn"))
                reviewed = statistics.mean(r["panels"][p]["reviewed_score"] for p in PANELS)
                intent = statistics.mean(r["panels"][p]["intent_recovery"] for p in PANELS)
                self.assertFalse(r["intent_recovery_redistributed"])
                cq = code_quality(reviewed, intent)
                self.assertAlmostEqual(r["code_quality"], cq, places=9)
                self.assertAlmostEqual(r["combined_33"], combined(r, cq), places=9)
                self.assertAlmostEqual(r["combined_unjudged_zero"], r["combined_33"], places=9)
                self.assertAlmostEqual(r["combined_20_profile"], combined(r, cq, 0.20), places=9)
                for p in PANELS:
                    alone = code_quality(r["panels"][p]["reviewed_score"], r["panels"][p]["intent_recovery"])
                    self.assertAlmostEqual(r["combined_single_judge"][p], combined(r, alone), places=9)
            else:
                self.assertTrue(r["judged"].startswith("not judged"))
                self.assertEqual((r["code_quality"], r["combined_33"], r["scored_panels"]), (None, None, []))
                self.assertEqual(r["combined_unjudged_zero"], 0)
        capped = [r for r in self.rows if r["status"] == "request_cap"]
        self.assertTrue(all(r["model_requests"] == 300 and r["kiro_stop_reason"] == "max_turn_requests" and not r["finished"] for r in capped))
        self.assertEqual([round(100 * r["functional"], 1) for r in capped], [85.7, 78.6, 73.3])
        cellar = next(r for r in self.rows if r["status"] == "no_source_change")
        self.assertEqual((cellar["functional"], cellar["automated_quality"], cellar["security"]), (0, None, None))
        self.assertEqual(sum(1 for r in self.rows if r["functional"] == 1), 14)
        self.assertEqual(sum(r["hidden_behaviours_fixed"] for r in self.rows), 194)
        self.assertEqual(sum(r["hidden_behaviours"] for r in self.rows), 231)
        self.assertEqual([(r["task"], r["security"]) for r in self.judged if r["security"] < 1], [("legacy-freightcore-binary-parity", 0.95)])
        longest = max(self.rows, key=lambda r: r["duration_s"])
        self.assertEqual((longest["task"], round(longest["duration_s"] / 60, 1)), ("legacy-granarycore-binary-parity", 53.8))
        self.assertTrue(min(r["started_at"] for r in self.rows).startswith("2026-12-03T17:11"))
        self.assertTrue(max(r["finished_at"] for r in self.rows).startswith("2026-12-04T03:49"))
        discarded = self.runs["discarded_attempts"]
        self.assertEqual(len(discarded), 1)
        self.assertEqual(discarded[0]["task"], "legacy-hedgecore-binary-parity")

    def test_runs_csv_and_scores_csv(self):
        with (DATA / "runs.csv").open(newline="") as source:
            csv_rows = {r["run_id"]: r for r in csv.DictReader(source)}
        self.assertEqual(len(csv_rows), RUNS)
        for r in self.rows:
            c = csv_rows[r["run_id"]]
            self.assertEqual(c["status"], r["status"])
            self.assertAlmostEqual(float(c["combined_unjudged_zero"]), r["combined_unjudged_zero"], delta=5.1e-5)
            self.assertAlmostEqual(float(c["kiro_credits"]), r["kiro_credits"], delta=5.1e-5)
            if r["status"] == "judged":
                self.assertAlmostEqual(float(c["combined_33"]), r["combined_33"], delta=5.1e-5)
                self.assertEqual(c["scored_panels"], "sol+grok")
            else:
                self.assertEqual((c["combined_33"], c["code_quality"], c["scored_panels"]), ("", "", ""))
        with (ROOT / "assets/data/swe-v4-amazon-ergo-v335-scores.csv").open(newline="") as source:
            scores = list(csv.DictReader(source))
        self.assertEqual([(s["model"], s["effort"], s["n"], s["runs"], s["passed_of_23"]) for s in scores], [("Amazon Ergo 1.0", "default", "19", "23", "14")])
        self.assertAlmostEqual(float(scores[0]["combined_33"]), self.group["combined_33"]["mean"], places=4)
        self.assertAlmostEqual(float(scores[0]["combined_unjudged_zero"]), self.group["combined_unjudged_zero"]["mean"], places=4)
        self.assertAlmostEqual(float(scores[0]["total_kiro_credits"]), self.group["kiro_credits_total"], places=4)

    def test_group_matches_runs_and_card(self):
        g = self.group
        self.assertEqual((g["model"], g["effort"], g["runs"], g["n"], g["timeouts"], g["unpublished_runs"], g["one_panel_runs"]), ("ergo", "default", 23, 19, 0, 0, 0))
        self.assertEqual((g["passed"], g["passed_all_runs"], g["hidden_behaviours_fixed"], g["hidden_behaviours"], g["request_cap_runs"]), (14, 14, 194, 231, 3))
        for field in ("combined_33", "code_quality", "reviewed_score", "intent_recovery", "readability", "maintainability"):
            values = [r[field] if field in r else statistics.mean(r["panels"][q][field] for q in PANELS) for r in self.judged]
            mean, se = mean_se(values)
            self.assertAlmostEqual(g[field]["mean"], mean, places=9, msg=field)
            self.assertAlmostEqual(g[field]["se"], se, places=9, msg=field)
        mean, se = mean_se([r["combined_unjudged_zero"] for r in self.rows])
        self.assertAlmostEqual(g["combined_unjudged_zero"]["mean"], mean, places=9)
        self.assertAlmostEqual(g["minutes"]["mean"], statistics.mean(r["duration_s"] / 60 for r in self.rows), places=9)
        self.assertAlmostEqual(g["kiro_credits_total"], sum(r["kiro_credits"] for r in self.rows), places=6)
        self.assertEqual((g["usd"], g["raw_tokens"], g["output_tokens"]), (None, None, None))
        values = (g["combined_33"]["mean"], g["combined_33"]["se"], g["combined_unjudged_zero"]["mean"], g["code_quality"]["mean"],
                  g["minutes"]["mean"], g["kiro_credits"]["mean"])
        for value, expected in zip(values, CARD):
            self.assertAlmostEqual(value, expected, delta=5e-5)
        self.assertEqual((round(g["by_panel"]["sol"]["mean"], 2), round(g["by_panel"]["grok"]["mean"], 2)), (78.84, 73.14))
        self.assertEqual({p: round(g["combined_single_judge"][p]["mean"], 2) for p in PANELS}, {"sol": 86.11, "grok": 84.10})
        t = self.econ["totals"]["ergo"]
        self.assertEqual((t["runs"], t["usd"], t["raw_tokens"], round(t["kiro_credits"], 1), round(t["kiro_credits_discarded"], 1), round(t["solver_hours"], 2)),
                         (RUNS, None, None, 1637.3, 75.5, 10.15))
        self.assertIsNone(self.econ["pricing"])

    def test_judges_and_protocol(self):
        for judge in PANELS:
            record = self.calibration[judge]
            self.assertEqual((record["taken_under"], record["passed"], record["call_count"]), ("code-quality-maintenance-v3.35", True, 80))
            self.assertEqual((record["allowance_used"], record["failing_gates"]), (False, []))
            self.assertEqual(len(record["gates"]), 20)
            self.assertTrue(all(g["passed"] for g in record["gates"].values()))
        p = self.protocols
        self.assertEqual({k: v["model"] for k, v in p["scored_panel"].items()}, {"sol": "gpt-6.1-sol", "grok": "cursor-grok-4.6-medium"})
        v324 = json.loads((ROOT / "assets/data/swe-v4-haiku55-v324/judge-protocols.json").read_text())
        v327 = json.loads((ROOT / "assets/data/swe-v4-deepseek-flash-v327/judge-protocols.json").read_text())
        self.assertEqual(p["scored_panel"]["grok"], v324["scored_panel"]["grok"])
        prose = ("seat", "neutrality")  # the seat's story and the lab it is neutral for; every setting must match v3.27
        self.assertEqual({k: v for k, v in p["scored_panel"]["sol"].items() if k not in prose}, {k: v for k, v in v327["scored_panel"]["sol"].items() if k not in prose})
        self.assertEqual(p["scored_panel"]["sol"]["neutrality"], "neutral for Amazon submissions")
        for key in ("rubric", "system", "probe_instruction", "match_instruction", "schemas", "weights", "seed", "repeats", "gate_allowance"):
            self.assertEqual(p[key], v324[key], key)
        self.assertEqual(p["counted_calls"], {q: {"calibration": 80, "primary": 19, "repeat": 5, "pairwise": 0, "probe": 19, "match": 19} for q in PANELS})
        self.assertEqual(p["second_attempts"], {"sol": 1, "grok": 1})
        self.assertEqual(p["second_attempt_causes"], {"sol": {"Matched quirk must cite a listed departure": 1}, "grok": {"JSON syntax error": 1}})
        self.assertEqual([(x["panel"], x["stage"], x["submission"]) for x in p["operator_recoveries"]], [("sol", "match", "submission-005")])
        self.assertEqual(p["display_name"]["accepted_renames_recorded"], 142)
        self.assertEqual((p["unpublished"], p["one_panel"], p["quota_stops"]), ([], [], None))
        self.assertEqual(p["round"], {"tag": "bench/2026-12-06-amazon-ergo-judging-v335", "commit": "1e45e5fae5e63a51088b9f54b5f630189bb695b3"})
        self.assertEqual(p["earlier_round"]["protocol"], "code-quality-maintenance-v3.34")
        self.assertEqual(p["judge_pins"]["cursor_version"]["version"], "2026.10.01-e373342")
        self.assertEqual(p["judging_window_utc"]["chain"], "2026-12-06T15:32Z to 2026-12-06T17:43Z, from the operator's chain log")
        for name in ("runs.json", "groups.json", "calibration.json", "judge-protocols.json", "economics.json", "provenance.json", "README.md", "REPRODUCING.md"):
            text = (DATA / name).read_text()
            for mark in (chr(0x2014), chr(0x2013), chr(0), *ENTITIES, "/Users/", "/home/", "/private/", "/var/folders/", "SWE v4",
                         "no model on the board", "no model on this board", "data.sqlite3", "KIRO_API_KEY"):
                self.assertNotIn(mark, text, name)
            self.assertNotIn("ultra", text.lower(), name)


class ErgoPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page_html = PAGE.read_text()
        cls.page = IndexParser()
        cls.page.feed(cls.page_html)
        cls.text = plain(cls.page_html)
        cls.group = json.loads((DATA / "groups.json").read_text())[0]
        cls.rows = json.loads((DATA / "runs.json").read_text())["rows"]

    def section(self, start, end):
        return plain(self.page_html[self.page_html.index(f'id="{start}"'):self.page_html.index(f'id="{end}"')])

    def test_no_placeholders_left(self):
        left = {name: (ROOT / name).read_text().count(PLACEHOLDER) for name in TOUCHED}
        self.assertEqual({name: n for name, n in left.items() if n}, {})

    def test_structure_writing_and_links(self):
        for markup in (self.page_html, MODEL_PAGE.read_text()):
            parser = IndexParser()
            parser.feed(markup)
            text = plain(markup)
            self.assertEqual(parser.structure_errors, [])
            self.assertEqual(parser.structure, [])
            self.assertEqual(len(parser.ids), len(set(parser.ids)))
            for mark in (chr(0x2014), chr(0x2013), "/Users/", "SWE v4", "ultra", "no model on the board", "no model on this board"):
                self.assertNotIn(mark, text, mark)
            for entity in ENTITIES:
                self.assertNotIn(entity, markup)
        links_resolve(self, self.page)
        model = IndexParser()
        model.feed(MODEL_PAGE.read_text())
        for link in model.links:  # relative links on the model page resolve from models/
            if "://" in link or link.startswith(("#", "mailto:")):
                continue
            self.assertTrue((ROOT / "models" / link.split("#")[0].split("?")[0]).resolve().is_file(), link)
        self.assertIn(f'<link rel="canonical" href="{URL}">', self.page_html)
        self.assertIn("intent/post?text=Amazon%20Ergo%201.0%20on%20VulcanBench%20Frontier%20v4", self.page_html)
        self.assertIn("Morgan Linton", self.text)
        self.assertNotIn(".pdf", self.page_html)
        self.assertEqual(self.page_html.count("https://github.com/morganlinton/vulcanbench-amazon-ergo-traces"), 2)  # resource tile and withheld note
        for target in ("https://github.com/morganlinton/VulcanBench", "https://github.com/morganlinton/VulcanBench/blob/main/docs/DECISIONS.md",
                       "https://github.com/morganlinton/VulcanBench/blob/main/harness/agent/kiro_cli.py",
                       "https://github.com/morganlinton/VulcanBench/blob/main/docs/judging/maintenance-v3-operations.md"):
            self.assertIn(f'href="{target}"', self.page_html)

    def test_tables_match_the_bundle(self):
        g = self.group
        for r in self.rows:
            task = r["task"].removeprefix("legacy-").removesuffix("-binary-parity").removesuffix("-order-book-parity")
            row = self.page_html[self.page_html.index(f'<tr data-task="{task}">'):]
            row = plain(row[:row.index("</tr>")].replace("</td>", "|").replace("</th>", "|")).split("|")
            judged = r["status"] == "judged"
            self.assertEqual(row[:5], [task, f'{100 * r["functional"]:.1f}', f'{r["hidden_behaviours_fixed"]}/{r["hidden_behaviours"]}',
                                       f'{r["combined_33"]:.2f}' if judged else "not judged", f'{r["code_quality"]:.2f}' if judged else ""], task)
            self.assertEqual(row[6:9], [f'{r["duration_s"] / 60:.1f}', f'{r["kiro_credits"]:.1f}', str(r["model_requests"])], task)
        column = self.section("column", "tasks")
        for value in (f'{g["combined_33"]["mean"]:.2f}', f'{g["combined_33"]["se"]:.2f}', f'{g["combined_unjudged_zero"]["mean"]:.2f}',
                      f'{g["combined_20_profile"]["mean"]:.2f}', f'{g["code_quality"]["mean"]:.2f}', f'{g["readability"]["mean"]:.1f}',
                      f'{g["maintainability"]["mean"]:.1f}', f'{g["intent_recovery"]["mean"]:.1f}', f'{g["functional_all_runs"]["mean"]:.2f}',
                      f'{g["minutes"]["mean"]:.1f}', f'{g["kiro_credits"]["mean"]:.1f}', f'{g["model_requests"]["mean"]:.1f}', "14/23", "194/231"):
            self.assertIn(value, column, value)
        cq = self.section("code-quality", "judges")
        for p in PANELS:
            self.assertIn(f'{g["by_panel"][p]["mean"]:.1f}', cq, p)
        judges = self.section("judges", "run-notes")
        for p in PANELS:
            self.assertIn(f'{g["combined_single_judge"][p]["mean"]:.2f}', judges, p)
        credits = self.section("credits", "board")
        for value in ("1,637.3", "41.1", "249.6", "609.4", "75.5", "1.2 times", "not zero", "3,328"):
            self.assertIn(value, credits, value)
        self.assertEqual(sum(r["model_requests"] for r in self.rows), 3328)

    def test_comparison_matches_the_board(self):
        board = board_rows()
        ergo = board["Amazon Ergo", "default"]
        # The page describes the board as published on December 9, 2026: columns added later (Muse Ember 1.1) are set aside and ranks recounted.
        earlier = sorted((r for r in board.values() if r["model"] != "Muse Ember 1.1"), key=lambda r: int(r["rank"]))
        self.assertEqual((earlier.index(ergo) + 1, len(earlier), ergo["n"], ergo["passed"]), (64, 101, "19", "14"))
        comparison = self.page_html[self.page_html.index('id="comparison"'):self.page_html.index('id="credits"')]
        for model, effort, name, key in COMPARATORS:
            b = board[model, effort]
            self.assertEqual(b["best_effort"], "True", model)
            row = comparison[comparison.index(f'data-compare="{key}"'):]
            row = row[:row.index("</tr>")]
            self.assertIn(name, row)
            self.assertIn(f'<td>{float(b["combined_33"]):.2f}</td><td>{float(b["combined_33_se"]):.2f}</td><td>{b["n"]}</td><td>{b["passed"]}/23</td>'
                          f'<td>{float(b["code_quality"]):.2f}</td><td>{float(b["mean_minutes"]):.1f}</td>', row, model)
        text = plain(comparison)
        neon, fable, astra, grok = (board["Gemini 4 Neon", "high"], board["Fable 5.2", "max"], board["GPT-6.2 Astra", "max"], board["Grok 4.7", "extra-high"])
        e_comb, e_cq = float(ergo["combined_33"]), float(ergo["code_quality"])
        for value in (float(neon["combined_33"]) - e_comb, float(fable["combined_33"]) - e_comb, e_cq - float(astra["code_quality"]),
                      e_cq - float(neon["code_quality"]), float(grok["code_quality"]) - e_cq, float(fable["code_quality"]) - e_cq):
            self.assertIn(f"{value:.2f}", text)
        self.assertIn("not calibrated against each other", text)

    def test_required_disclosures(self):
        header = plain(self.page_html[self.page_html.index("<article"):self.page_html.index('id="how-it-works"')])
        for needle in ("Kiro CLI 3.8.1", "Kiro Pro+", "withdrew them", "14 of the 23", "77.86", "85.11", "64th", "archived on December 5", "run on request"):
            self.assertIn(needle, header, needle)
        notes = plain(self.page_html[self.page_html.index('id="tasks"'):self.page_html.index('id="comparison"')])
        for needle in ("300 model requests", "does not let a user change", "plain reply text", "no source file"):
            self.assertIn(needle, notes, needle)
        board = self.section("board", "code-quality")
        for needle in ("64th of the board’s 101", "18th", "70.31", "21st", "Minutes view only", "§§§ footnote", "only column judged by GPT-6.1 Sol and Grok 4.6"):
            self.assertIn(needle, board, needle)
        judges = self.section("judges", "run-notes")
        for needle in ("GPT-6.1 Sol", "Grok 4.6", "Codex CLI 0.159.0", "2026.10.01-e373342", "Neither lab is Amazon", "v3.34", "billing error",
                       "all 20 gates without the one-gate allowance", "142 counted calls", "no pairwise checks", "malformed JSON", "numbered the departures from one",
                       "Grok 4.6 Medium", "December 6", "15:32", "17:43"):
            self.assertIn(needle, judges, needle)
        run = self.section("run-notes", "reproduce")
        for needle in ("amazon-ergo", "3.8.1", "self-update turned off", "web, MCP and subagents excluded", "December 2 at 15:25 Pacific",
                       "23 Low runs and 5 Medium runs", "max_tokens", "75.5 credits", "owner", "bench/2026-12-03-amazon-ergo-frontier-v4-default",
                       "17:11 UTC to 03:49 UTC"):
            self.assertIn(needle, run, needle)
        self.assertIn("never compared with Routine v1 Code quality", self.text)
        self.assertIn("Summed solver time is 10.15 hours", self.text)

    def test_card_pinned(self):
        name, sha, width, height = CARD_PNG
        data = (ROOT / "assets/cards" / name).read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), sha)
        self.assertEqual((int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")), (width, height))
        self.assertIn(f'src="/assets/cards/{name}" width="1600" height="900"', self.page_html)  # 16:9, shown at the feature-card size
        self.assertIn(f'<meta property="og:image" content="https://vulcanbench.com/assets/cards/{name}">', self.page_html)
        self.assertIn(f'<meta property="og:image:width" content="{width}">', self.page_html)
        self.assertIn(f'<meta property="og:image:height" content="{height}">', self.page_html)
        provenance = json.loads((DATA / "provenance.json").read_text())["source_artifacts_sha256"]
        self.assertEqual(provenance["ergo-vs-frontier.png"], sha)


class ErgoSiteTests(unittest.TestCase):
    def test_model_page_links_report(self):
        markup = MODEL_PAGE.read_text()
        self.assertIn('href="../benchmarks/swe-v4-amazon-ergo-v335.html"', markup)
        self.assertIn(f'<link rel="canonical" href="{MODEL_URL}">', markup)
        self.assertIn('href="https://github.com/morganlinton/vulcanbench-amazon-ergo-traces"', markup)
        for value in ("85.11", "70.31", "77.86", "14 of 23", "64th of 101", "1,637.3", "first Amazon model"):
            self.assertIn(value, plain(markup), value)

    def test_site_references(self):
        for name in ("benchmarks.html", "sitemap.xml", "feed.xml", "llms.txt", "README.md", "index.html", "models/amazon-ergo.html"):
            self.assertIn("swe-v4-amazon-ergo-v335.html", (ROOT / name).read_text(), name)
        self.assertIn('href="models/amazon-ergo.html"', (ROOT / "benchmarks.html").read_text())
        self.assertIn("swe-v4-amazon-ergo-v335/", (ROOT / "assets/data/README.md").read_text())
        sitemap = (ROOT / "sitemap.xml").read_text()
        for page_url in (URL, MODEL_URL):
            self.assertIn(f"<loc>{page_url}</loc>", sitemap)
        item = next(i for i in (ROOT / "feed.xml").read_text().split("<item>") if f"<link>{URL}</link>" in i)
        self.assertIn("09 Dec 2026", item)
        self.assertNotIn(chr(0x2014), item)
        leaderboard = (ROOT / "leaderboard.html").read_text()
        self.assertIn('<a href="benchmarks/swe-v4-amazon-ergo-v335.html">Amazon Ergo</a>', leaderboard)
        self.assertEqual(len(re.findall(r'"key":"ergo","effort":"default"', leaderboard)), 1)
        self.assertIn("Amazon Ergo and Muse Ember 1.1, run on request, were added on 2026-12-09 and 2026-12-15", leaderboard)
        index = (ROOT / "benchmarks.html").read_text()
        self.assertLess(index.index("swe-v4-amazon-ergo-v335.html"), index.index("swe-v4-gpt62-astra-v333.html"))
        home = (ROOT / "index.html").read_text()
        self.assertLess(home.index("swe-v4-amazon-ergo-v335.html"), home.index("swe-v4-gpt62-astra-v333.html"))
        self.assertIn("leaderboard-v4.js?v=11", leaderboard)


if __name__ == "__main__":
    unittest.main()
