"""Stdlib checks for the Muse Ember 1.1 bundle (v3.36), its report page, its two cards, its model page and the site links to them."""

import csv
import hashlib
import json
import re
import statistics
import unittest
from pathlib import Path

from check_benchmark_index import IndexParser
from test_swe_v4_v324 import label, links_resolve, plain

ROOT = Path(__file__).resolve().parents[1]
SLUG = "swe-v4-muse-ember11-v336"
DATA = ROOT / "assets/data" / SLUG
PAGE = ROOT / "benchmarks" / f"{SLUG}.html"
MODEL_PAGE = ROOT / "models/muse-ember-1-1.html"
URL = f"https://vulcanbench.com/benchmarks/{SLUG}.html"
MODEL_URL = "https://vulcanbench.com/models/muse-ember-1-1.html"
TRACES = "https://github.com/morganlinton/vulcanbench-muse-ember11-traces"
EFFORTS = ("low", "medium", "high", "extra-high", "max")
PANELS = ("sol", "grok")
PLACEHOLDER = "{{" + "TBD:"  # spelled in two parts so this line does not count itself
ENTITIES = ("&" + "mdash;", "&" + "ndash;")  # spelled in parts so this file carries no dash entity
RUNS = 115
# Meta's list rates for Muse Ember 1.1 per million tokens, as the harness recorded them on 2026-12-10.
RATES = {"input": 0.07, "cached_input": 0.002, "output": 0.35}
# Ember's rows in both harness card tables (docs/results/swe-v4-muse-ember11-2026-12/ember-vs-frontier-efforts.csv and
# ember-vs-price-peers-efforts.csv, which carry identical Ember rows), to four places:
# combined, its standard error, Code quality, minutes and $ per task; then judged runs and tasks passed.
CARD = {"low": (84.5303, 2.4100, 73.6473, 16.1316, 0.0789), "medium": (81.5503, 3.2023, 73.6482, 22.8738, 0.0845),
        "high": (85.5916, 1.2532, 70.9296, 19.8650, 0.0935), "extra-high": (85.4352, 1.6850, 72.5491, 29.3186, 0.1356),
        "max": (84.5848, 2.5894, 74.4296, 25.2246, 0.0993)}
CARD_COUNTS = {"low": (23, 15), "medium": (22, 13), "high": (23, 15), "extra-high": (23, 15), "max": (22, 18)}
# Copied byte for byte from the harness (docs/results/swe-v4-muse-ember11-2026-12/ember-vs-frontier.png and ember-vs-price-peers.png,
# 2400x1350), shown at 1600x900: site file, sha256, width, height and the harness name the provenance record lists it under.
CARD_PNGS = (("swe-v4-muse-ember11-v336.png", "e509838250e790845da8deeb8e0c5c85dec83f10f5ccfb38389b6a4cf120b9eb", 2400, 1350, "ember-vs-frontier.png"),
             ("swe-v4-muse-ember11-v336-price-peers.png", "4bf903f50c311829e3c0a50cc5f95aef8bbbbc512a14f6f0e445f76ce2434521", 2400, 1350,
              "ember-vs-price-peers.png"))
# Comparators on the page and the cards, by published board name: the frontier card, then the price-peers card.
FRONTIER = {"opus55": "Opus 5.5", "gpt62sol": "GPT-6.2 Sol"}
PEERS = {"dsflash": "DeepSeek V4.1 Flash", "gpt61terra": "GPT-6.1 Terra"}
FLASH_EFFORTS = ("low", "high", "max")  # the only levels DeepSeek V4.1 Flash ran
BOARD_NAME = "Muse Ember 1.1"
TIMEOUT = ("medium", "legacy-lodgecore-binary-parity")
UNPUBLISHED = ("max", "legacy-codeccore-binary-parity")
ONE_PANEL = ("extra-high", "legacy-tallycore-binary-parity")
NEVER_SOLVED = ("cellarcore", "paddockcore", "settlecore")
TOUCHED = (f"benchmarks/{SLUG}.html", "models/muse-ember-1-1.html", "benchmarks.html", "index.html", "feed.xml", "llms.txt", "leaderboard.html",
           "README.md", "assets/data/README.md", f"assets/data/{SLUG}/README.md", f"assets/data/{SLUG}/REPRODUCING.md",
           "scripts/test_swe_v4_board.py", "scripts/test_swe_v4_v336.py")


def code_quality(reviewed, intent):
    return reviewed if intent is None else (0.24 * reviewed + 0.09 * intent) / 0.33


def combined(r, cq, weight=0.33):
    other = (0.5 - weight) / 2
    return 100 * (.5 * r["functional"] + other * r["automated_quality"] + other * r["security"] + weight * cq / 100)


def priced(u):
    return ((u["input_tokens"] - u["cached_input_tokens"]) * RATES["input"] + u["cached_input_tokens"] * RATES["cached_input"]
            + u["output_tokens"] * RATES["output"]) / 1e6


def mean_se(values):
    return statistics.mean(values), statistics.stdev(values) / len(values) ** .5


def short(task):
    return task.removeprefix("legacy-").removesuffix("-binary-parity").removesuffix("-order-book-parity")


def ordinal(n):
    n = int(n)
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def board_rows():
    with (ROOT / "assets/data/swe-v4-board.csv").open(newline="") as source:
        return {(r["model"], r["effort"]): r for r in csv.DictReader(source)}


def compare_cells(b, e, se=None):
    """One comparison row as the page writes it, from a board row: three decimals for cost, since Ember's is under ten cents.

    se is the bundle's unrounded standard error for Ember's own rows: the board CSV keeps four places, and rounding 1.6850 again would print 1.69 for 1.68498."""
    se = float(b["combined_33_se"]) if se is None else se
    return (f'<td>{label(e)}</td><td>{float(b["combined_33"]):.2f}</td><td>{se:.2f}</td><td>{b["n"]}</td>'
            f'<td>{b["passed"]}/23</td><td>{float(b["mean_minutes"]):.1f}</td><td>{float(b["mean_raw_tokens"]) / 1e6:.2f}M</td>'
            f'<td>${float(b["mean_usd"]):.3f}</td><td>{float(b["code_quality"]):.2f}</td>')


class EmberBundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = json.loads((DATA / "runs.json").read_text())
        cls.rows = cls.runs["rows"]
        cls.groups = {g["effort"]: g for g in json.loads((DATA / "groups.json").read_text())}
        cls.calibration = json.loads((DATA / "calibration.json").read_text())
        cls.protocols = json.loads((DATA / "judge-protocols.json").read_text())
        cls.econ = json.loads((DATA / "economics.json").read_text())

    def test_every_run_recomputes(self):
        self.assertEqual(len(self.rows), RUNS)
        self.assertEqual(len({(r["effort"], r["task"]) for r in self.rows}), RUNS)
        self.assertEqual((self.runs["published"], self.runs["unpublished"], self.runs["timeouts"]), (113, 1, 1))
        self.assertEqual({(r["effort"], r["task"]): r["status"] for r in self.rows if r["status"] != "judged"},
                         {TIMEOUT: "timeout", UNPUBLISHED: "unpublished"})
        self.assertEqual([(r["effort"], r["task"]) for r in self.rows if r["one_panel_note"]], [ONE_PANEL])
        for r in self.rows:
            key = (r["effort"], r["task"])
            self.assertEqual(r["model"], "ember11")
            self.assertEqual(r["functional"] == 1, r["hidden_behaviours_fixed"] == r["hidden_behaviours"])
            self.assertEqual(r["integrity_audit"], {"web": "no_web", "benchmark_data_paths": 0, "answer_key_paths": 0, "contaminated": False,
                                                    "outside_workspace": "Muse Code's own per-run session folder only"})
            self.assertEqual((r["solver_cli_version"], r["requested_model"], r["reported_model"], r["model_identity"]),
                             ("Muse Code 1.4.28 (1.4.28-R10562.1)", "muse-ember-1.1", "muse-ember-1.1", "provider-reported"))
            self.assertEqual(r["requested_effort"], "xhigh" if r["effort"] == "extra-high" else r["effort"])
            self.assertEqual(r["source_tag"], "bench/2026-12-10-muse-ember11-frontier-v4")
            u = r["token_usage"]  # every run is priced, the timeout included
            self.assertEqual(u["uncached_input_tokens"], u["input_tokens"] - u["cached_input_tokens"])
            self.assertEqual(r["raw_tokens"], u["input_tokens"] + u["output_tokens"])
            self.assertLessEqual(u["reasoning_output_tokens"], u["output_tokens"])  # reasoning is part of output
            self.assertAlmostEqual(r["estimated_usd"], priced(u), delta=1e-6)
            if key == TIMEOUT:
                self.assertTrue(r["judged"].startswith("timeout: the run hit the flat 3-hour task bound"))
                self.assertFalse(r["finished"])
                self.assertGreaterEqual(r["duration_s"], 10800)
                self.assertEqual((r["functional"], r["automated_quality"], r["security"], r["hidden_behaviours_fixed"]), (0, None, None, 0))
                self.assertEqual((r["code_quality"], r["combined_33"], r["combined_timeouts_zero"], r["scored_panels"], r["panels"]), (None, None, 0, [], None))
                continue
            self.assertTrue(r["finished"] and r["duration_s"] < 10800)
            self.assertEqual(r["judged_under"], "code-quality-maintenance-v3.36")
            if key == UNPUBLISHED:
                self.assertTrue(r["judged"].startswith("unpublished: Grok 4.6's intent probe has no valid response"))
                self.assertIn("by hand", r["judged"])
                self.assertEqual(r["functional"], 1)
                for field in ("reviewed_score", "intent_recovery", "code_quality", "combined_33", "combined_timeouts_zero", "combined_20_profile",
                              "intent_recovery_redistributed"):
                    self.assertIsNone(r[field], field)
                self.assertEqual((r["combined_single_judge"], r["scored_panels"]), ({p: None for p in PANELS}, []))
                self.assertIn("by hand", r["panels"]["grok"]["invalid"])
                continue
            self.assertEqual(r["judged"], "published")
            scored = ["sol"] if key == ONE_PANEL else list(PANELS)
            self.assertEqual(r["scored_panels"], scored)
            reviewed = statistics.mean(r["panels"][p]["reviewed_score"] for p in scored)
            intent = statistics.mean(r["panels"][p]["intent_recovery"] for p in scored)
            self.assertFalse(r["intent_recovery_redistributed"])
            cq = code_quality(reviewed, intent)
            self.assertAlmostEqual(r["code_quality"], cq, places=9)
            self.assertAlmostEqual(r["combined_33"], combined(r, cq), places=9)
            self.assertAlmostEqual(r["combined_timeouts_zero"], r["combined_33"], places=9)
            self.assertAlmostEqual(r["combined_20_profile"], combined(r, cq, 0.20), places=9)
            for p in PANELS:
                if p not in scored:
                    self.assertIsNone(r["combined_single_judge"][p])
                    self.assertIn("invalidate_unrecoverable_primary", r["panels"][p]["invalid"])
                    continue
                alone = code_quality(r["panels"][p]["reviewed_score"], r["panels"][p]["intent_recovery"])
                self.assertAlmostEqual(r["combined_single_judge"][p], combined(r, alone), places=9)
        self.assertEqual([sum(1 for r in self.rows if r["effort"] == e) for e in EFFORTS], [23] * 5)
        self.assertEqual([sum(1 for r in self.rows if r["effort"] == e and r["functional"] == 1) for e in EFFORTS], [15, 13, 15, 15, 18])
        tasks = sorted({r["task"] for r in self.rows})
        solved = {short(t): sum(1 for r in self.rows if r["task"] == t and r["functional"] == 1) for t in tasks}
        self.assertEqual(tuple(t for t, n in solved.items() if n == 0), NEVER_SOLVED)
        self.assertEqual(sum(1 for n in solved.values() if n == 5), 11)
        # Five runs score 0 on function: the timeout, and four that fixed 7 of 9 hidden behaviours but broke existing behaviour.
        zero = [(r["effort"], short(r["task"]), r["hidden_behaviours_fixed"]) for e in EFFORTS for r in self.rows if r["effort"] == e and r["functional"] == 0]
        self.assertEqual(zero, [("low", "matchcore", 7), ("medium", "lodgecore", 0), ("medium", "matchcore", 7), ("medium", "pacecore", 7), ("max", "pacecore", 7)])
        insecure = sorted((r["security"], r["effort"], short(r["task"])) for r in self.rows if r["security"] is not None and r["security"] < 1)
        self.assertEqual((len(insecure), insecure[0], {s for s, _, _ in insecure[1:]}), (10, (0.0, "max", "lodgecore"), {0.95}))
        longest = max((r for r in self.rows if r["finished"]), key=lambda r: r["duration_s"])
        self.assertEqual((longest["effort"], short(longest["task"]), round(longest["duration_s"] / 60, 1), longest["functional"]), ("max", "lodgecore", 166.3, 1))
        dearest = max(self.rows, key=lambda r: r["estimated_usd"])
        self.assertEqual((dearest["effort"], short(dearest["task"]), round(dearest["estimated_usd"], 2), round(dearest["duration_s"] / 60, 1)),
                         ("extra-high", "tallycore", 0.70, 150.6))
        self.assertTrue(min(r["started_at"] for r in self.rows).startswith("2026-12-11T02:01"))
        self.assertTrue(max(r["finished_at"] for r in self.rows).startswith("2026-12-14T03:04"))
        discarded = self.runs["discarded_attempts"]
        self.assertEqual([(d["effort"], d["task"], d["scored"]) for d in discarded], [(*TIMEOUT, False)])
        self.assertIn("the host went to sleep 2 hours 35 minutes into this attempt (2026-12-11)", discarded[0]["note"])

    def test_runs_csv_and_scores_csv(self):
        with (DATA / "runs.csv").open(newline="") as source:
            csv_rows = {r["run_id"]: r for r in csv.DictReader(source)}
        self.assertEqual(len(csv_rows), RUNS)
        for r in self.rows:
            c = csv_rows[r["run_id"]]
            self.assertEqual(c["status"], r["status"])
            self.assertEqual(c["combined_33"] == "", r["status"] != "judged")
            self.assertEqual(c["scored_panels"], "+".join(r["scored_panels"]))
            if r["status"] == "judged":
                self.assertAlmostEqual(float(c["combined_33"]), r["combined_33"], delta=5.1e-5)
                self.assertEqual(c["combined_grok_only"] == "", (r["effort"], r["task"]) == ONE_PANEL)
            self.assertEqual(c["combined_timeouts_zero"], "" if r["status"] == "unpublished" else f'{r["combined_timeouts_zero"]:.4f}')
            self.assertAlmostEqual(float(c["estimated_usd"]), r["estimated_usd"], delta=5.1e-7)
            self.assertEqual((int(c["raw_tokens"]), int(c["model_calls"])), (r["raw_tokens"], r["model_calls"]))
        with (ROOT / f"assets/data/{SLUG}-scores.csv").open(newline="") as source:
            scores = {r["effort"]: r for r in csv.DictReader(source)}
        self.assertEqual(list(scores), list(EFFORTS))
        for e, g in self.groups.items():
            s = scores[e]
            self.assertEqual(s["model"], BOARD_NAME)
            self.assertAlmostEqual(float(s["combined_33"]), g["combined_33"]["mean"], places=4)
            self.assertAlmostEqual(float(s["combined_timeouts_zero"]), g["combined_timeouts_zero"]["mean"], places=4)
            self.assertEqual((int(s["n"]), int(s["runs"]), int(s["timeouts"]), int(s["unpublished_runs"]), int(s["passed_of_23"])),
                             (g["n"], 23, g["timeouts"], g["unpublished_runs"], g["passed_all_runs"]))
            self.assertAlmostEqual(float(s["mean_usd"]), g["usd"]["mean"], places=6)

    def test_groups_match_runs_and_cards(self):
        self.assertEqual(list(self.groups), list(EFFORTS))
        for e in EFFORTS:
            g = self.groups[e]
            rs = [r for r in self.rows if r["effort"] == e]
            judged = [r for r in rs if r["status"] == "judged"]
            self.assertEqual((g["runs"], g["n"], g["timeouts"], g["unpublished_runs"], g["one_panel_runs"]),
                             (23, len(judged), int(e == "medium"), int(e == "max"), int(e == "extra-high")))
            self.assertEqual((g["n"], g["passed_all_runs"]), CARD_COUNTS[e])
            self.assertEqual(g["passed_all_runs"], sum(1 for r in rs if r["functional"] == 1))
            self.assertEqual(g["hidden_behaviours_fixed"], sum(r["hidden_behaviours_fixed"] for r in rs))
            self.assertEqual(g["hidden_behaviours"], 231)
            for field in ("combined_33", "code_quality", "combined_20_profile"):
                mean, se = mean_se([r[field] for r in judged])
                self.assertAlmostEqual(g[field]["mean"], mean, places=9, msg=(e, field))
                self.assertAlmostEqual(g[field]["se"], se, places=9, msg=(e, field))
            # The timeout counts as 0; the unpublished run has no combined score and stays out.
            zeroed = [r["combined_timeouts_zero"] for r in rs if r["combined_timeouts_zero"] is not None]
            self.assertEqual(len(zeroed), 22 if e == "max" else 23)
            self.assertAlmostEqual(g["combined_timeouts_zero"]["mean"], statistics.mean(zeroed), places=9)
            for p in PANELS:
                reviews = [r["panels"][p]["reviewed_score"] for r in judged if p in r["scored_panels"]]
                self.assertEqual(g["by_panel"][p]["n"], len(reviews))
                self.assertAlmostEqual(g["by_panel"][p]["mean"], statistics.mean(reviews), places=9)
                alone = [r["combined_single_judge"][p] for r in judged if p in r["scored_panels"]]
                self.assertAlmostEqual(g["combined_single_judge"][p]["mean"], statistics.mean(alone), places=9)
            self.assertAlmostEqual(g["functional_all_runs"]["mean"], statistics.mean(100 * r["functional"] for r in rs), places=9)
            self.assertAlmostEqual(g["minutes"]["mean"], statistics.mean(r["duration_s"] / 60 for r in rs), places=9)
            self.assertAlmostEqual(g["minutes_median"], statistics.median(r["duration_s"] / 60 for r in rs), places=9)
            self.assertAlmostEqual(g["usd"]["mean"], statistics.mean(r["estimated_usd"] for r in rs), places=9)
            self.assertAlmostEqual(g["usd_total"], sum(r["estimated_usd"] for r in rs), places=6)
            self.assertAlmostEqual(g["raw_tokens"]["mean"], statistics.mean(r["raw_tokens"] for r in rs), places=3)
            reasoning = [r["token_usage"]["reasoning_output_tokens"] for r in rs]
            self.assertAlmostEqual(g["reasoning_output_tokens"]["mean"], statistics.mean(reasoning), places=6)
            self.assertAlmostEqual(g["reasoning_output_tokens_median"], statistics.median(reasoning), places=6)
            values = (g["combined_33"]["mean"], g["combined_33"]["se"], g["code_quality"]["mean"], g["minutes"]["mean"], g["usd"]["mean"])
            for value, expected in zip(values, CARD[e]):
                self.assertAlmostEqual(value, expected, delta=5e-5, msg=e)
        g = self.groups
        self.assertEqual([round(g[e]["combined_33"]["mean"], 2) for e in EFFORTS], [84.53, 81.55, 85.59, 85.44, 84.58])
        self.assertEqual([round(g[e]["code_quality"]["mean"], 2) for e in EFFORTS], [73.65, 73.65, 70.93, 72.55, 74.43])
        self.assertEqual(round(g["medium"]["combined_timeouts_zero"]["mean"], 2), 78.00)
        self.assertEqual([g[e]["hidden_behaviours_fixed"] for e in EFFORTS], [215, 199, 216, 213, 218])
        # The score does not rise with effort: High is best, Medium lowest, the other four within about a point.
        self.assertEqual((max(EFFORTS, key=lambda e: g[e]["combined_33"]["mean"]), min(EFFORTS, key=lambda e: g[e]["combined_33"]["mean"])), ("high", "medium"))
        four = [g[e]["combined_33"]["mean"] for e in EFFORTS if e != "medium"]
        self.assertEqual(f"{max(four) - min(four):.2f}", "1.06")
        self.assertLess(max(four) - min(four), min(g[e]["combined_33"]["se"] for e in EFFORTS if e != "medium"))
        # Reasoning does: the median run's reasoning tokens rise at every step; the mean peaks at Extra-high.
        medians = [g[e]["reasoning_output_tokens_median"] for e in EFFORTS]
        self.assertEqual(medians, sorted(medians))
        self.assertEqual([f"{m / 1e3:.1f}" for m in medians], ["28.7", "38.9", "46.8", "51.2", "62.8"])
        self.assertEqual([f'{g[e]["reasoning_output_tokens"]["mean"] / 1e3:.1f}' for e in EFFORTS], ["61.3", "74.8", "84.7", "128.4", "93.0"])
        # GPT-6.1 Sol rates Ember's code several points above Grok 4.6 at every level.
        gaps = [g[e]["by_panel"]["sol"]["mean"] - g[e]["by_panel"]["grok"]["mean"] for e in EFFORTS]
        self.assertEqual([f"{x:.1f}" for x in gaps], ["7.9", "8.6", "7.0", "4.6", "6.0"])
        t = self.econ["totals"]["ember11"]
        self.assertEqual((t["runs"], round(t["usd"], 2), t["raw_tokens"], round(t["solver_hours"], 2)), (RUNS, 11.31, 2058621607, 43.48))
        self.assertAlmostEqual(t["usd"], sum(r["estimated_usd"] for r in self.rows), places=6)
        self.assertEqual(self.econ["rates_per_million"]["ember11"], RATES)
        self.assertEqual(self.econ["pricing_verified"], "2026-12-10")
        self.assertEqual([x["solver_fallback_runs"] for x in self.econ["groups"]], [0] * 5)

    def test_judges_and_protocol(self):
        for judge in PANELS:
            record = self.calibration[judge]
            self.assertEqual((record["taken_under"], record["passed"], record["call_count"]), ("code-quality-maintenance-v3.36", True, 80))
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
        self.assertEqual(p["scored_panel"]["sol"]["neutrality"], "neutral for Meta submissions")
        self.assertIn("Muse Spark 1.3 is a Meta model and cannot judge a Meta submission", p["why_this_panel"])
        for key in ("rubric", "system", "probe_instruction", "match_instruction", "schemas", "weights", "seed", "repeats", "gate_allowance"):
            self.assertEqual(p[key], v324[key], key)
        calls = {q: {"calibration": 80, "primary": 114, "repeat": 5, "pairwise": 10, "probe": 114, "match": 114} for q in PANELS}
        calls["grok"]["match"] = 113  # no match follows the invalid Max codeccore probe
        self.assertEqual(p["counted_calls"], calls)
        self.assertEqual((sum(calls["sol"].values()), sum(calls["grok"].values())), (437, 436))
        self.assertEqual(p["second_attempts"], {"sol": 18, "grok": 9})
        self.assertEqual(p["second_attempt_causes"], {"sol": {"Matched quirk must cite a listed departure": 17, "Unsupported evidence excerpt": 1},
                                                      "grok": {"Unsupported evidence excerpt": 8, "JSON syntax error": 1}})
        self.assertEqual(p["display_name"]["accepted_renames_recorded"], 433)
        # The one unpublished row: no frozen rule fired, and the record says the marker was written by hand.
        self.assertEqual([(u["submission"], u["effort"], u["task"], u["panel"], u["stage"], u["functional"]) for u in p["unpublished"]],
                         [("submission-109", *UNPUBLISHED, "grok", "probe", 1)])
        unpublished = p["unpublished"][0]
        self.assertTrue(unpublished["rule"].startswith("none fired"))
        self.assertIn("by hand", unpublished["rule"])
        self.assertEqual(set(unpublished["malformed_attempts"]), {"1", "2"})
        self.assertIn("v3.32 submission-048", unpublished["precedent"])
        self.assertTrue(unpublished["owner_decision"].startswith("none recorded for this call: the owner was told on 2026-12-14"))
        # The one row scored by one judge, by a frozen rule.
        self.assertEqual([(o["submission"], o["effort"], o["task"], o["invalid_panel"], o["stage"], o["rule"], o["scored_from"]) for o in p["one_panel"]],
                         [("submission-011", *ONE_PANEL, "grok", "primary", "invalidate_unrecoverable_primary", "sol")])
        # Twelve recoveries, all by frozen rules: eleven of Sol's matches renumbered, one Grok review re-wrapped.
        methods = sorted((x["panel"], x["stage"], x["method"]) for x in p["operator_recoveries"])
        self.assertEqual(methods, [("grok", "primary", "excerpt re-wrapped to source line breaks")]
                         + [("sol", "match", "one-based departure indexes moved to zero-based; statuses untouched")] * 11)
        # Two quota stops, each resumed on the same call with no answer discarded.
        self.assertEqual([(q["panel"], q["stage"], q["call"], q["archived_attempts"]) for q in p["quota_stops"]],
                         [("grok", "calibration", "control-7-r2", 1), ("sol", "match", "submission-070", 1)])
        self.assertTrue(all("no answer was discarded" in q["resolution"] for q in p["quota_stops"]))
        self.assertIn("429", p["quota_stops"][1]["finding"])
        self.assertTrue(p["quota_stops"][1]["resumed_by"].startswith("the operator, by hand"))
        self.assertEqual(p["round"], {"tag": "bench/2026-12-13-muse-ember11-judging-v336", "commit": "6b25b00a5c14a08e48c85ca1d9f97a8222625d04"})
        self.assertEqual(p["judge_pins"]["cursor_version"]["version"], "2026.10.01-e373342")
        self.assertEqual(p["judge_pins"]["codex"]["version"], "0.159.0")
        windows = p["judging_window_utc"]["windows"]
        self.assertEqual([w[:38] for w in windows], ["2026-12-14T03:34Z to 2026-12-14T06:50Z", "2026-12-14T13:58Z to 2026-12-14T20:06Z",
                                                     "2026-12-14T20:07Z to 2026-12-14T20:19Z"])
        self.assertEqual(p["population"]["cells"], {f"ember11/{e}": 22 if e == "medium" else 23 for e in EFFORTS})
        self.assertEqual([(x["effort"], x["task"]) for x in p["population"]["excluded"]], [TIMEOUT])
        provenance = json.loads((DATA / "provenance.json").read_text())["source_artifacts_sha256"]
        self.assertEqual(sorted(k for k in provenance if "operator-invalid" in k),
                         ["v3.36/calls/grok/primary/submission-011/operator-invalid.json", "v3.36/calls/grok/probe/submission-109/operator-invalid.json"])
        for name in ("runs.json", "groups.json", "calibration.json", "judge-protocols.json", "economics.json", "provenance.json", "README.md", "REPRODUCING.md"):
            text = (DATA / name).read_text()
            for mark in (chr(0x2014), chr(0x2013), chr(0), *ENTITIES, "/Users/", "/home/", "/private/", "/var/folders/", "SWE v4",
                         "no model on the board", "no model on this board"):
                self.assertNotIn(mark, text, name)
            self.assertNotIn("ultra", text.lower(), name)

    def test_bundle_docs_state_the_caveats(self):
        readme = " ".join((DATA / "README.md").read_text().split())
        g = self.groups
        for e in EFFORTS:  # the README's per-level table
            row = (f'| {e} | 23 | {g[e]["n"]} | {g[e]["combined_33"]["mean"]:.2f} | {g[e]["combined_33"]["se"]:.2f} | '
                   f'{g[e]["combined_timeouts_zero"]["mean"]:.2f} | {g[e]["code_quality"]["mean"]:.2f} | {g[e]["passed_all_runs"]} | '
                   f'{g[e]["hidden_behaviours_fixed"]} | {g[e]["minutes"]["mean"]:.1f} | {g[e]["usd"]["mean"]:.3f} |')
            self.assertIn(row, readme, e)
        for needle in ("marked the call invalid by hand", "No owner decision is recorded for this call", "113 of the 114 runs eligible for judging are published",
                       "GPT-6.1 Sol alone", "Medium's combined score is 78.00", "host's sleep broke", "$0.07 input, $0.002 cached input and $0.35 output",
                       "nothing was billed per token", "$11.31", "Neither lab is Meta", "cannot judge a Meta submission",
                       "both passed all 20 gates without the one-gate allowance", "437 counted calls", "recorded it 433 times",
                       "The round stopped twice and resumed on the same calls; no vote was discarded", "returned 429",
                       "cellarcore, paddockcore and settlecore", "not calibrated against each other", "DeepSeek V4.1 Flash was run at low, high and max only"):
            self.assertIn(needle, readme, needle)
        for e in EFFORTS:
            for p in PANELS:
                self.assertIn(f'{g[e]["combined_single_judge"][p]["mean"]:.2f}', readme, (e, p))
        guide = (DATA / "REPRODUCING.md").read_text()
        for needle in ("test_swe_v4_v336.py", "scripts/export_swe_v4_v336_evidence.py", "harness/maintenance_review_v336.py", "harness/agent/muse_code.py",
                       "scripts/cii-v4-board/run_ember_sweep.py", "scripts/cii-v4-board/build_ember_population.py",
                       "scripts/cii-v4-board/make_ember_vs_frontier_card.py", "scripts/cii-v4-board/make_ember_vs_price_peers_card.py",
                       "docs/results/swe-v4-muse-ember11-2026-12", "marked invalid by", "for panel in sol grok"):
            self.assertIn(needle, guide, needle)


class EmberPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page_html = PAGE.read_text()
        cls.page = IndexParser()
        cls.page.feed(cls.page_html)
        cls.text = plain(cls.page_html)
        cls.groups = {g["effort"]: g for g in json.loads((DATA / "groups.json").read_text())}
        cls.rows = json.loads((DATA / "runs.json").read_text())["rows"]
        cls.board = board_rows()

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
        self.assertIn("<title>Muse Ember 1.1 across effort levels | VulcanBench</title>", self.page_html)
        self.assertIn("-heading\">Muse Ember 1.1 across every effort level</h1>", self.page_html)
        self.assertIn("intent/post?text=Muse%20Ember%201.1%20across%20every%20effort%20level%20on%20VulcanBench%20Frontier%20v4", self.page_html)
        self.assertEqual(self.page_html.count('<script src="/share.js?v=3" defer></script>'), 1)
        self.assertIn("December 15, 2026", self.text)
        self.assertIn("Morgan Linton", self.text)
        self.assertNotIn(".pdf", self.page_html)
        self.assertEqual(self.page_html.count(TRACES), 3)  # resource tile, helper-call note and withheld note
        self.assertIn("not recorded call by call", self.text)
        self.assertIn("GitHub, all 115 runs, full content", self.page_html)
        self.assertIn("published separately, in full", self.text)
        self.assertNotIn("tructure only", self.page_html)
        self.assertNotIn("structure-only", self.page_html)
        for target in ("https://github.com/morganlinton/VulcanBench", "https://github.com/morganlinton/VulcanBench/blob/main/docs/DECISIONS.md",
                       "https://github.com/morganlinton/VulcanBench/blob/main/harness/agent/muse_code.py",
                       "https://github.com/morganlinton/VulcanBench/blob/main/docs/judging/maintenance-v3-operations.md",
                       f"https://github.com/morganlinton/VulcanBenchCOM/blob/main/assets/data/{SLUG}/REPRODUCING.md"):
            self.assertIn(f'href="{target}"', self.page_html)

    def test_tables_match_the_bundle(self):
        g = self.groups
        self.assertEqual(set(self.page.rows), {("ember11", e) for e in EFFORTS})
        for e in EFFORTS:
            row = self.page.rows["ember11", e]
            self.assertEqual(row[1:6], [label(e), f'{g[e]["combined_33"]["mean"]:.2f}', f'{g[e]["combined_33"]["se"]:.2f}',
                                        f'{g[e]["combined_timeouts_zero"]["mean"]:.2f}', f'{g[e]["combined_20_profile"]["mean"]:.2f}'])
            self.assertEqual(row[6:10], [f'{g[e]["code_quality"]["mean"]:.2f}', f'{g[e]["readability"]["mean"]:.1f}',
                                         f'{g[e]["maintainability"]["mean"]:.1f}', f'{g[e]["intent_recovery"]["mean"]:.1f}'])
            self.assertEqual(row[-3:], [f'{g[e]["n"]}/23', f'{g[e]["passed_all_runs"]}/23', f'{g[e]["minutes"]["mean"]:.1f}'])
            cells = (f'<td>23</td><td>${g[e]["usd"]["mean"]:.3f}</td><td>${g[e]["usd_total"]:.2f}</td><td>{g[e]["raw_tokens"]["mean"] / 1e6:.2f}M</td>'
                     f'<td>{g[e]["output_tokens"]["mean"] / 1e3:.1f}K</td><td>{g[e]["reasoning_output_tokens"]["mean"] / 1e3:.1f}K</td>'
                     f'<td>{g[e]["reasoning_output_tokens_median"] / 1e3:.1f}K</td><td>{100 * g[e]["cached_input_share"]["mean"]:.1f}%</td>'
                     f'<td>{g[e]["model_calls"]["mean"]:.1f}</td><td>{g[e]["minutes"]["mean"]:.1f}</td><td>{g[e]["minutes_median"]:.1f}</td>')
            self.assertIn(f'<tr data-econ-effort="{e}"><th scope="row">{label(e)}</th>{cells}', self.page_html, e)
        total = sum(g[e]["usd_total"] for e in EFFORTS)
        tokens = sum(g[e]["raw_tokens_total"] for e in EFFORTS)
        self.assertIn(f'<tr data-econ-effort="sweep"><th scope="row">Full sweep</th><td>115</td><td>${total / RUNS:.3f}</td><td>${total:.2f}</td>'
                      f'<td>{tokens / 1e6:,.0f}M</td>', self.page_html)

        def line(name, cell):
            return f'<th scope="row">{name}</th>' + "".join(f"<td>{cell(g[e])}</td>" for e in EFFORTS)

        for name, cell in (("Combined score", lambda x: f'{x["combined_33"]["mean"]:.2f}'), ("Standard error", lambda x: f'{x["combined_33"]["se"]:.2f}'),
                           ("Timeouts counted as 0", lambda x: f'{x["combined_timeouts_zero"]["mean"]:.2f}'), ("Judged runs", lambda x: x["n"]),
                           ("Tasks passed", lambda x: f'{x["passed_all_runs"]}/23'), ("Hidden behaviours fixed", lambda x: f'{x["hidden_behaviours_fixed"]}/231'),
                           ("Minutes per task", lambda x: f'{x["minutes"]["mean"]:.1f}'), ("Median minutes", lambda x: f'{x["minutes_median"]:.1f}'),
                           ("API-equivalent $ per task", lambda x: f'${x["usd"]["mean"]:.3f}'),
                           ("Runs with no intent denominator", lambda x: x["intent_recovery_redistributed_runs"]),
                           ("Rated by GPT-6.1 Sol", lambda x: f'{x["by_panel"]["sol"]["mean"]:.1f}'), ("Rated by Grok 4.6", lambda x: f'{x["by_panel"]["grok"]["mean"]:.1f}'),
                           ("Standard error of Code quality", lambda x: f'{x["code_quality"]["se"]:.2f}')):
            self.assertIn(line(name, cell), self.page_html, name)
        judges = self.section("judges", "run-notes")
        for e in EFFORTS:
            for p in PANELS:
                self.assertIn(f'{g[e]["combined_single_judge"][p]["mean"]:.2f}', judges, (e, p))
        notes = plain(self.page_html[self.page_html.index('id="results"'):self.page_html.index('id="tasks"')])
        for e in EFFORTS:  # functional over all 23 runs; lint and security over the judged runs
            for value in (g[e]["functional_all_runs"]["mean"], g[e]["automated_quality"]["mean"], g[e]["security"]["mean"]):
                self.assertIn(f"{value:.2f}", notes, e)
        cost = self.section("cost", "board")
        for e in EFFORTS:
            self.assertIn(f'${g[e]["usd"]["mean"]:.3f} at {label(e)}', cost, e)
            self.assertIn(f'{g[e]["reasoning_output_tokens_median"] / 1e3:.1f}K', cost, e)

    def test_task_table_matches_the_runs(self):
        tasks = sorted({short(r["task"]) for r in self.rows})
        self.assertEqual(self.page_html.count("<tr data-task="), len(tasks))
        for task in tasks:
            runs = {r["effort"]: r for r in self.rows if short(r["task"]) == task}
            row = self.page_html[self.page_html.index(f'<tr data-task="{task}">'):]
            row = plain(row[:row.index("</tr>")].replace("</td>", "|").replace("</th>", "|")).split("|")
            cells = ["timeout" if runs[e]["status"] == "timeout" else f'{100 * runs[e]["functional"]:.1f}' for e in EFFORTS]
            self.assertEqual(row[:7], [task, *cells, f'{sum(1 for e in EFFORTS if runs[e]["functional"] == 1)}/5'], task)
        section = self.section("tasks", "comparison")
        for needle in ("Eleven tasks are solved at all five levels", "cellarcore, paddockcore and settlecore are solved at none",
                       "13 of its 14", "13 of its 15", "only level that solves codeccore, depotcore and granarycore"):
            self.assertIn(needle, section, needle)

    def test_comparisons_match_the_board(self):
        board, g = self.board, self.groups
        ember = {e: board[BOARD_NAME, e] for e in EFFORTS}
        for e in EFFORTS:  # the board row is the bundle's aggregate
            self.assertAlmostEqual(float(ember[e]["combined_33"]), g[e]["combined_33"]["mean"], delta=5e-5)
            self.assertEqual((int(ember[e]["n"]), int(ember[e]["passed"])), CARD_COUNTS[e])
        frontier = self.page_html[self.page_html.index('id="comparison"'):self.page_html.index('id="price-peers"')]
        peers = self.page_html[self.page_html.index('id="price-peers"'):self.page_html.index('id="cost"')]
        for attr, markup, comparators in (("data-compare", frontier, FRONTIER), ("data-peer", peers, PEERS)):
            for key, name in {"ember": BOARD_NAME, **comparators}.items():
                levels = FLASH_EFFORTS if key == "dsflash" else EFFORTS
                self.assertEqual(markup.count(f'{attr}="{key}-'), len(levels), key)
                for e in levels:
                    row = markup[markup.index(f'{attr}="{key}-{e}"'):]
                    self.assertAlmostEqual(float(ember[e]["combined_33_se"]), g[e]["combined_33"]["se"], delta=5e-5)
                    own = g[e]["combined_33"]["se"] if key == "ember" else None
                    self.assertIn(compare_cells(board[name, e], e, own), row[:row.index("</tr>")], (key, e))
        ours = {e: float(ember[e]["combined_33"]) for e in EFFORTS}
        lead = {key: {e: float(board[name, e]["combined_33"]) - ours[e] for e in EFFORTS if (name, e) in board}
                for key, name in {**FRONTIER, **PEERS}.items()}
        text = plain(frontier)
        # GPT-6.2 Sol and Claude Opus 5.5 lead at every level; Opus 5.5 by least at Low.
        self.assertTrue(all(x > 0 for key in FRONTIER for x in lead[key].values()))
        for value in (min(lead["gpt62sol"].values()), max(lead["gpt62sol"].values()), lead["opus55"]["low"],
                      min(lead["opus55"][e] for e in EFFORTS[1:]), max(lead["opus55"][e] for e in EFFORTS[1:])):
            self.assertIn(f"{value:.2f}", text)
        self.assertEqual((f'{min(lead["gpt62sol"].values()):.2f}', f'{max(lead["opus55"].values()):.2f}', f'{lead["opus55"]["low"]:.2f}'), ("3.27", "9.31", "1.83"))
        for key, name in FRONTIER.items():
            ratios = [float(board[name, e]["mean_usd"]) / g[e]["usd"]["mean"] for e in EFFORTS]
            fmt = "{:.1f}" if key == "gpt62sol" else "{:.0f}"
            self.assertIn(f"{fmt.format(min(ratios))} to {fmt.format(max(ratios))} times as much", text, key)
        for needle in ("Muse Spark 1.3 and Grok 4.6, under v3.15 and v3.31", "not calibrated against each other", "its own lab’s harness",
                       "Muse Code, Claude Code, Codex", "API-equivalent at each model’s list price"):
            self.assertIn(needle, text, needle)
        text = plain(peers)
        # DeepSeek V4.1 Flash leads at each level it ran, for slightly less; Ember leads GPT-6.1 Terra until Max.
        self.assertEqual(set(lead["dsflash"]), set(FLASH_EFFORTS))
        self.assertIn("scores " + ", ".join(f'{lead["dsflash"][e]:.2f}' for e in ("low", "high")) + f' and {lead["dsflash"]["max"]:.2f} points above Ember', text)
        self.assertTrue(all(3 < x < 4.2 for x in lead["dsflash"].values()))
        self.assertTrue(all(float(board[PEERS["dsflash"], e]["mean_usd"]) < g[e]["usd"]["mean"] for e in FLASH_EFFORTS))
        self.assertTrue(all(lead["gpt61terra"][e] < 0 for e in EFFORTS[:4]) and lead["gpt61terra"]["max"] > 0)
        self.assertIn("by " + ", ".join(f'{-lead["gpt61terra"][e]:.2f}' for e in EFFORTS[:3]) + f' and {-lead["gpt61terra"]["extra-high"]:.2f} points', text)
        self.assertIn(f'{lead["gpt61terra"]["max"]:.2f} points above Ember', text)
        for needle in ("run at Low, High and Max only", "Muse Spark 1.3 and GPT-6.1 Sol (v3.27)", "Muse Spark 1.3 and Grok 4.6 (v3.29)",
                       "shares one judge with each", "not calibrated against each other", "its own lab’s harness"):
            self.assertIn(needle, text, needle)

    def test_board_placement(self):
        board = self.board
        rows = sorted(board.values(), key=lambda r: int(r["rank"]))
        ember = {e: board[BOARD_NAME, e] for e in EFFORTS}
        best = sorted((r for r in rows if r["best_effort"] == "True"), key=lambda r: -float(r["combined_33"]))
        place = [r["model"] for r in best].index(BOARD_NAME) + 1
        self.assertEqual([e for e in EFFORTS if ember[e]["best_effort"] == "True"], ["high"])
        # As published on December 15, 2026: High is 64th of 106 columns and Ember 18th of 23 models at their best levels.
        self.assertEqual((ember["high"]["rank"], len(rows), place, len(best)), ("64", 106, 18, 23))
        section = self.section("board", "code-quality")
        self.assertIn(f'ranks {ordinal(ember["high"]["rank"])} of the board’s {len(rows)} model and effort columns', section)
        self.assertIn("By level it ranks " + ", ".join(f'{label(e)} {ordinal(ember[e]["rank"])}' for e in EFFORTS[:4])
                      + f' and Max {ordinal(ember["max"]["rank"])}', section)
        self.assertIn(f"Among the {len(best)} models at their best levels it is {ordinal(place)}", section)
        self.assertIn("above " + ", ".join(r["model"] for r in best[place:-1]) + f" and {best[-1]['model']}", section)
        above = rows[int(ember["high"]["rank"]) - 2]
        self.assertIn(f'just below {above["model"]} at {label(above["effort"])} ({float(above["combined_33"]):.2f})', section)
        priced = [r for r in rows if r["mean_usd"]]
        cheaper = [r for r in priced if float(r["mean_usd"]) < float(ember["low"]["mean_usd"])]
        self.assertEqual((len(cheaper), sorted({r["model"] for r in cheaper})), (8, ["DeepSeek V4.1 Flash", "GPT-5.6 Luna", "GPT-6 Luna"]))
        self.assertIn(f"eight of the board’s {len(priced)} priced columns cost less per task than Ember at Low", section)
        wonder = next(r for r in best if r["model"] == "Muse Wonder Full")
        self.assertIn(f'{float(wonder["combined_33"]):.2f} at its best level ({label(wonder["effort"])}, {ordinal(wonder["rank"])})', section)
        for needle in (f'{self.groups["medium"]["combined_timeouts_zero"]["mean"]:.2f}', "¶¶¶ footnote",
                       "Ember and Amazon Ergo are the only columns judged by GPT-6.1 Sol and Grok 4.6", "not calibrated against each other"):
            self.assertIn(needle, section, needle)
        self.assertEqual({r["model"] for r in rows if r["protocol"] in ("code-quality-maintenance-v3.35", "code-quality-maintenance-v3.36")},
                         {"Amazon Ergo", BOARD_NAME})

    def test_required_disclosures(self):
        header = plain(self.page_html[self.page_html.index("<article"):self.page_html.index('id="how-it-works"')])
        for needle in ("Meta’s smallest model", "muse-ember-1.1", "released on December 8, 2026", "Muse Code 1.4.28", "subscription sign-in in Standard mode",
                       "13 to 18 of the 23 tasks", "does not buy a better score", "85.59", "81.55", "64th", "GPT-6.1 Sol and Grok 4.6",
                       "cannot judge a Meta submission", "3-hour task bound", "marked invalid by hand", "archived on December 5", "run on request"):
            self.assertIn(needle, header, needle)
        across = self.section("across-efforts", "results")
        for needle in ("December 11, 2026, 02:01 UTC, to December 14, 03:04 UTC", "does not rise with effort", "within 1.06 points",
                       "less than one standard error", "78.00 with its timeout counted as 0", "Of the 114 runs that finished, 113 carry a published",
                       "nothing was billed per token", "$11.31 for 115 runs", "43.5 hours"):
            self.assertIn(needle, across, needle)
        results = plain(self.page_html[self.page_html.index('id="results"'):self.page_html.index('id="tasks"')])
        for needle in ("Max codeccore has no published Code quality score, and the marker behind that was applied by hand", "not valid JSON",
                       "stray closing brace", "quoted a line that is not in the code", "No frozen rule covers that pair",
                       "the operator marked the call invalid by hand", "precedent of v3.32", "two Gemini 4 Neon runs unpublished",
                       "was told on December 14", "The run passed every hidden test", "113 of the 114 runs eligible for judging are published",
                       "Extra-high tallycore is scored by one judge", "quoted code the submission does not contain", "invalidate_unrecoverable_primary",
                       "from GPT-6.1 Sol alone", "Medium lodgecore reached the 3-hour bound", "It was a rerun", "kept unscored",
                       "broke existing behaviour", "Max lodgecore, at 0"):
            self.assertIn(needle, results, needle)
        cost = self.section("cost", "board")
        for needle in ("$0.07 input, $0.002 cached input and $0.35 output", "2026-12-10", "not bills", "nothing was billed per token", "$11.31",
                       "more at every step", "not one setting under five names", "128.4K at Extra-high", "93.0K at Max", "not priced twice",
                       "134 goal-reminder observer calls and 17 context-compaction calls", "does not count them", "would add $1.23, or 11%", "session traces show each one"):
            self.assertIn(needle, cost, needle)
        cq = self.section("code-quality", "judges")
        gaps = [self.groups[e]["by_panel"]["sol"]["mean"] - self.groups[e]["by_panel"]["grok"]["mean"] for e in EFFORTS]
        self.assertIn(f"by {gaps[0]:.1f} points on the reviewed score at Low, " + ", ".join(f"{x:.1f} at {label(e)}" for x, e in zip(gaps[1:4], EFFORTS[1:4]))
                      + f" and {gaps[4]:.1f} at Max", cq)
        judges = self.section("judges", "run-notes")
        for needle in ("GPT-6.1 Sol", "Grok 4.6", "Codex CLI 0.159.0", "2026.10.01-e373342", "Neither lab is Meta", "cannot judge a Meta submission",
                       "the owner chose this pair on December 13", "all 20 gates without the one-gate allowance", "437 counted calls", "made 436",
                       "second attempt on 18 calls", "second attempt on 9 calls", "Eleven of those matches numbered the departures from one",
                       "re-wraps an excerpt", "(by hand)", "Grok 4.6 Medium", "recorded it 433 times",
                       "The round stopped twice and resumed on the same calls, with no vote discarded", "03:34 UTC", "06:50 UTC", "22:50 PST",
                       "Codex returned 429", "13:58 UTC", "05:58 PST", "archived the stopped attempt by hand", "20:06 UTC", "20:19 UTC",
                       "One Grok calibration call also met a quota error", "rerun by the frozen quota rule", "No sweep ran during or between the windows",
                       "The best level is High under Sol and Extra-high under Grok"):
            self.assertIn(needle, judges, needle)
        run = self.section("run-notes", "reproduce")
        for needle in ("muse-ember-1.1", "1.4.28", "pinned by the hash of its binary", "skill-reminder plugin off", "web tools off", "High Usage plan",
                       "Contributor mode off", "xhigh", "lid was closed on December 11", "2 hours 35 minutes into Medium lodgecore", "kept unscored",
                       "The 43 runs scored before the sleep", "bench/2026-12-10-muse-ember11-frontier-v4", "166.3 minutes",
                       "02:01 UTC, to December 14, 03:04 UTC", "per-run session folder"):
            self.assertIn(needle, run, needle)
        self.assertIn("never compared with Routine v1 Code quality", self.text)
        self.assertIn("Summed solver time is 43.48 hours", self.text)

    def test_cards_pinned(self):
        provenance = json.loads((DATA / "provenance.json").read_text())["source_artifacts_sha256"]
        for name, sha, width, height, harness_name in CARD_PNGS:
            data = (ROOT / "assets/cards" / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), sha, name)
            self.assertEqual((int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")), (width, height), name)
            self.assertIn(f'src="/assets/cards/{name}" width="1600" height="900"', self.page_html)  # 16:9, shown at the feature-card size
            self.assertIn(f'href="/assets/cards/{name}" download', self.page_html)
            self.assertEqual(provenance[harness_name], sha, name)
        name, _, width, height, _ = CARD_PNGS[0]  # the frontier card is the page's social image
        self.assertIn(f'<meta property="og:image" content="https://vulcanbench.com/assets/cards/{name}">', self.page_html)
        self.assertIn(f'<meta name="twitter:image" content="https://vulcanbench.com/assets/cards/{name}">', self.page_html)
        self.assertIn(f'<meta property="og:image:width" content="{width}">', self.page_html)
        self.assertIn(f'<meta property="og:image:height" content="{height}">', self.page_html)
        self.assertEqual(self.page_html.count("<figure"), 2)


class EmberSiteTests(unittest.TestCase):
    def test_model_page_links_report(self):
        markup = MODEL_PAGE.read_text()
        text = plain(markup)
        groups = {g["effort"]: g for g in json.loads((DATA / "groups.json").read_text())}
        self.assertIn(f'href="../benchmarks/{SLUG}.html"', markup)
        for anchor in ("comparison", "price-peers", "cost"):
            self.assertIn(f'href="../benchmarks/{SLUG}.html#{anchor}"', markup)
            self.assertIn(f'id="{anchor}"', PAGE.read_text())
        self.assertIn(f'<link rel="canonical" href="{MODEL_URL}">', markup)
        self.assertIn("Model results &middot; Meta", markup)
        self.assertIn('href="muse-wonder-full.html"', markup)  # the other Meta model on the board
        self.assertEqual(markup.count(TRACES), 1)
        self.assertIn("vulcanbench-muse-ember11-traces", markup)
        self.assertIn("Full agent traces: Muse Ember 1.1 on Frontier v4", markup)
        self.assertNotIn("tructure only", markup)
        for e in EFFORTS:
            self.assertIn(f'{groups[e]["combined_33"]["mean"]:.2f} at {label(e)}', text, e)
        for value in ("judged n=23, 22, 23, 23, 22", "78.00 at Medium with its one 3-hour timeout counted as 0", "one Max run has no published Code quality score",
                      "Tasks passed 15, 13, 15, 15 and 18 of 23", "64th of 106", "$11.31", "GPT-6.1 Sol and Grok 4.6", "Standard mode", "December 15, 2026"):
            self.assertIn(value, text, value)

    def test_site_references(self):
        for name in ("benchmarks.html", "sitemap.xml", "feed.xml", "llms.txt", "README.md", "index.html", "models/muse-ember-1-1.html"):
            self.assertIn(f"{SLUG}.html", (ROOT / name).read_text(), name)
        self.assertIn('href="models/muse-ember-1-1.html"', (ROOT / "benchmarks.html").read_text())
        self.assertIn(f"{SLUG}/", (ROOT / "assets/data/README.md").read_text())
        sitemap = (ROOT / "sitemap.xml").read_text()
        for page_url in (URL, MODEL_URL):
            self.assertIn(f"<loc>{page_url}</loc>", sitemap)
        item = next(i for i in (ROOT / "feed.xml").read_text().split("<item>") if f"<link>{URL}</link>" in i)
        self.assertIn("VulcanBench Frontier v4", item)
        self.assertIn("15 Dec 2026", item)
        self.assertNotIn(chr(0x2014), item)
        leaderboard = (ROOT / "leaderboard.html").read_text()
        self.assertIn(f'<a href="benchmarks/{SLUG}.html">Muse Ember 1.1</a>', leaderboard)
        self.assertEqual(len(re.findall(r'"key":"ember11","effort":"[a-z-]+"', leaderboard)), 5)
        self.assertIn("Muse Ember 1.1, run on request, were added on 2026-12-09 and 2026-12-15", leaderboard)
        index = (ROOT / "benchmarks.html").read_text()
        self.assertLess(index.index(f"{SLUG}.html"), index.index("swe-v4-amazon-ergo-v335.html"))
        home = (ROOT / "index.html").read_text()
        self.assertLess(home.index(f"{SLUG}.html"), home.index("swe-v4-amazon-ergo-v335.html"))


if __name__ == "__main__":
    unittest.main()
