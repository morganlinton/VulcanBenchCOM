"""Export the public record of the Muse Ember 1.1 effort sweep on Frontier v4, judged under v3.36.

Adapted from the v3.31 GPT-6.2 Sol export (five levels, raw tokens, a row
scored by one judge, quota stops) with the v3.35 Amazon Ergo export's panel
checks (GPT-6.1 Sol and Grok 4.6), the v3.32 Gemini 4 Neon export's handling
of a row the frozen summary leaves unpublished, and the v3.26 Muse Wonder
export's Muse Code solver checks and timeout row. Same publication scope:
per-run scores, per-panel sub-scores, aggregates, judge protocol text,
calibration verdicts, raw tokens and API-equivalent cost. Raw prompts,
patches, quirk answer keys and host paths are withheld. Run from the site root:

    python3 scripts/export_swe_v4_v336_evidence.py --harness-root ../VulcanBench \\
        --judging ../VulcanBench-runs/<v3.36 run worktree>/runs-code-quality-maintenance-v3.36

--harness-root holds the sweep (runs-effort-muse-ember11), the population
record and cards in docs/results/swe-v4-muse-ember11-2026-12, the suite lock,
the sweep launcher and its log. --judging is the v3.36 round directory, which
lives in its run worktree.

What is particular to this sweep and its judging:

- Muse Code 1.4.28 on the owner's subscription sign-in, Standard mode
  (Contributor off). Muse reports the model it served; every run reports
  muse-ember-1.1. Cost is API-equivalent at Meta's list rates for Ember.
- One timeout. The Medium lodgecore run hit the flat 3-hour task bound and is
  not judged; it counts as a failed task and as 0 in combined_timeouts_zero.
  It was the rerun of an attempt the host's sleep broke, which is kept
  unscored in the sweep's infra-aborted folder.
- One unpublished row. Grok 4.6's intent probe of Max codeccore
  (submission-109) has no valid response: attempt 1 was not JSON, attempt 2
  carried a stray closing brace and quoted a line the code does not contain.
  No frozen rule covers that pair, so the operator marked the call invalid by
  hand on the v3.32 precedent, and the frozen summary publishes no Code
  quality score for it.
- One one-panel row. Grok 4.6's primary review of Extra-high tallycore
  (submission-011) quoted code the submission does not contain on both
  attempts; invalidate_unrecoverable_primary marked it invalid and the frozen
  summary publishes that submission from GPT-6.1 Sol alone.
- Two quota stops, no answer discarded: Grok's calibration call control-7-r2
  (resumed by the frozen quota rule) and Sol's match of submission-070 (Codex
  returned 429; the operator archived the attempt by hand because the 429 is
  in the stream, not in the receipt, and the same call was rerun).
- Twelve operator recoveries by frozen rules: eleven of Sol's matches through
  the one-based departure index rule and one Grok review through the excerpt
  re-wrap rule.
"""

import argparse
import csv
import hashlib
import json
import statistics
from collections import Counter
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
DEST = SITE / "assets/data/swe-v4-muse-ember11-v336"
SCORES = SITE / "assets/data/swe-v4-muse-ember11-v336-scores.csv"
# Card stem to the site copy, the card's key for Ember's rows, and each comparator's published board name.
CARDS = {
    "ember-vs-frontier": (SITE / "assets/cards/swe-v4-muse-ember11-v336.png", {"opus55": "Opus 5.5", "gpt62sol": "GPT-6.2 Sol"}),
    "ember-vs-price-peers": (SITE / "assets/cards/swe-v4-muse-ember11-v336-price-peers.png",
                             {"dsflash": "DeepSeek V4.1 Flash", "gpt61terra": "GPT-6.1 Terra"}),
}
CARD_MODEL = "ember"
EFFORTS = ("low", "medium", "high", "extra-high", "max")
PROVIDER_EFFORT = {"low": "low", "medium": "medium", "high": "high", "extra-high": "xhigh", "max": "max"}
MODEL = "ember11"
NAMES = {MODEL: "Muse Ember 1.1"}
SOLVER = "muse-code:muse-ember-1.1"
API_MODEL = "muse-ember-1.1"
PANELS = ("sol", "grok")
JUDGES = {"sol": "GPT-6.1 Sol", "grok": "Grok 4.6"}
WEIGHTS = {"functional": 0.50, "quality": 0.085, "security": 0.085, "code_quality": 0.33}
SPLIT_WITHOUT_L3 = {"l1": 0.24, "l2": 0.09}
# Meta's list rates for Muse Ember 1.1, as the sweep's price table recorded them on 2026-12-10.
RATES_PER_MILLION = {MODEL: {"input": 0.07, "cached_input": 0.002, "output": 0.35}}
PRICING_VERIFIED = "2026-12-10"
PROTOCOL_ID = "code-quality-maintenance-v3.36"
RESULTS = "docs/results/swe-v4-muse-ember11-2026-12"
LOCK = "tasks/coding-intelligence-index-v4/suite.lock.json"
SWEEP = "runs-effort-muse-ember11"
HOST_SLEEP = "infra-aborted/medium-legacy-lodgecore-binary-parity-25dab55f-hostsleep"
LAUNCHER = "scripts/cii-v4-board/run_ember_sweep.py"
SWEEP_LOG = "logs/muse-ember11.log"
TAG, COMMIT = "bench/2026-12-10-muse-ember11-frontier-v4", "1213d24e24db4e671bd79d974b97c8511dbaf0c7"
JUDGING_TAG, JUDGING_COMMIT = "bench/2026-12-13-muse-ember11-judging-v336", "6b25b00a5c14a08e48c85ca1d9f97a8222625d04"
CLI_VERSION = "Muse Code 1.4.28 (1.4.28-R10562.1)"
CLI_BINARY_SHA = "b1d3a4032de4adceb19e247e1a423d1c4b0edaf425b1627333413382411a956e"
V324_PROTOCOLS = SITE / "assets/data/swe-v4-haiku55-v324/judge-protocols.json"
V327_PROTOCOLS = SITE / "assets/data/swe-v4-deepseek-flash-v327/judge-protocols.json"
ORIGINAL_PROTOCOLS = {"v3.3": "b82da5987bb555443c9006e51e5a4d555c41858dc710140f0571bd90ed8a5eec"}
CODEX_VERSION = "0.159.0"
CODEX_LAUNCHER_SHA = "61b0194f3bb6534439c8d26a3ed57d0805f84b884588b761795323eeb92fcf70"
CODEX_NATIVE_SHA = "e89718aa1969bfc4a471277bdc4679a3a3529293de0a309909822dfd67ddb77a"
CURSOR_VERSION = "2026.10.01-e373342"
CURSOR_DIGEST = "dedbb877a8405b20e38a3dc32f38bf614bcd96d6e557f73eb6e99ff8c87b8a73"
CURSOR_LAUNCHER_SHA = "2ccc9a8e167797641448b5e5c936f006ba137a2555f117f38c5eb76a5238a233"
CURSOR_VERSIONS_DIR = Path.home() / ".local/share/cursor-agent/versions"
CURSOR_SELF_UPDATED = "2026.12.04-3564be9"
DISPLAY_FROZEN, DISPLAY_REPORTED = "Cursor Grok 4.6 Medium", "Grok 4.6 Medium"
DISPLAY_RENAMES = 433  # selected Grok calls whose operator_review records the accepted rename (all but the recovered review)
RETRIES = {"sol": 18, "grok": 9}  # calls with a second attempt under the frozen single-retry rule
RETRY_CAUSES = {"sol": {"Matched quirk must cite a listed departure": 17, "Unsupported evidence excerpt": 1},
                "grok": {"Unsupported evidence excerpt": 8, "JSON syntax error": 1}}
INDEX_METHOD = "one-based departure indexes moved to zero-based; statuses untouched"
REWRAP_METHOD = "excerpt re-wrapped to source line breaks"
INDEX_RECOVERIES = 11
REWRAP_RECOVERY = ("grok", "primary", "submission-075")
INVALID_MARKER = "operator-invalid.json"
TIMEOUT_S = 10800
TIMEOUTS = {("medium", "legacy-lodgecore-binary-parity")}
TIMEOUT_NOTE = ("timeout: the run hit the flat 3-hour task bound while still working, so there is no finished submission and it is "
                "excluded from judging; it counts as a failed task in every pass count and as a combined score of 0 in "
                "combined_timeouts_zero")
UNPUBLISHED = {"submission-109": ("max", "legacy-codeccore-binary-parity")}
UNPUBLISHED_NOTE = ("unpublished: Grok 4.6's intent probe has no valid response (attempt 1 was not valid JSON; attempt 2 carried a stray "
                    "closing brace and quoted a line the code does not contain), the operator marked the call invalid by hand on the "
                    "v3.32 precedent because no frozen rule covers that pair, and the frozen v3.36 summary publishes no Code quality "
                    "score for a submission whose probe is invalid")
ONE_PANEL = {"submission-011": ("extra-high", "legacy-tallycore-binary-parity")}
ONE_PANEL_NOTE = ("published from GPT-6.1 Sol alone: Grok 4.6's primary review has no valid response (both attempts quoted code the "
                  "submission does not contain), so the v3.36 summary scores the reviewed layer and intent recovery from Sol only, as "
                  "it does for any submission without two valid reviews")
QUOTA_CALLS = {("grok", "calibration", "control-7-r2"): "the frozen quota rule, after a 180-second wait",
               ("sol", "match", "submission-070"): "the operator, by hand: Codex's 429 is in the event stream, not in the receipt's "
                                                   "error text, so the frozen quota rule did not fire"}
FORBIDDEN = (chr(0x2014), chr(0x2013), chr(0), "/Users/", "/home/", "/private/", "/var/folders/")


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cursor_version_digest(version_dir):
    """The v3.24 runner's digest: sha256 over every shipped file in a Cursor version directory, skipping its transient lock folder."""
    h = hashlib.sha256()
    for p in sorted(version_dir.rglob("*")):
        rel = p.relative_to(version_dir)
        if not p.is_file() or rel.parts[0] == ".running":
            continue
        h.update(rel.as_posix().encode())
        h.update(b"\0")
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


def save(name, data):
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    assert not any(mark in text for mark in FORBIDDEN), name
    assert "SWE v4" not in text and "ultra" not in text.lower(), name
    (DEST / name).write_text(text)


def mean_se(values):
    values = list(values)
    return {"n": len(values), "mean": statistics.mean(values),
            "se": statistics.stdev(values) / len(values) ** 0.5 if len(values) > 1 else 0.0}


def composite(row, code_quality, weight):
    other = (0.5 - weight) / 2
    return 100 * (.5 * row["functional"] + other * row["quality"] + other * row["security"] + weight * code_quality / 100)


def code_quality_of(reviewed, intent):
    """The pre-registered 24 plus 9 split; with no intent denominator the 9 points move to the reviewed layer."""
    return reviewed if intent is None else (SPLIT_WITHOUT_L3["l1"] * reviewed + SPLIT_WITHOUT_L3["l2"] * intent) / WEIGHTS["code_quality"]


def muse_usage(run_dir):
    """The run's one muse_usage record: the main agent's calls. No call reported a second model, so there is no auxiliary usage; Muse Code's own goal-reminder and compaction calls are metered apart in the session log and are not in this record."""
    found = [json.loads(line) for line in (run_dir / "trace.jsonl").read_text().splitlines() if '"muse_usage"' in line]
    (event,) = [e for e in found if e.get("type") == "muse_usage"]
    assert not event["data"].get("auxiliary"), run_dir.name
    return event["data"]


def priced(tokens):
    """The API-equivalent cost of one run at the published list rates, cached input at the cache-read rate."""
    rate = RATES_PER_MILLION[MODEL]
    cached = tokens["cached_tokens"]
    return ((tokens["input_tokens"] - cached) * rate["input"] + cached * rate["cached_input"] + tokens["output_tokens"] * rate["output"]) / 1e6


def solver_facts(run_dir, effort, task, lock):
    """Checks every run must pass, and the facts each row carries from the solver side."""
    solver = read(run_dir / "summary.json")
    provider = PROVIDER_EFFORT[effort]
    assert solver["model"] == SOLVER and solver["task_id"] == task, run_dir.name
    assert solver["effort"]["requested"] == effort and solver["effort"]["provider_value"] == provider, run_dir.name
    agent = solver["cli_agent"]
    assert (agent["harness"], agent["harness_version"], agent["billing"], agent["auth_method"]) == (
        "muse-code", CLI_VERSION, "subscription", "subscription"), run_dir.name
    assert agent["requested_model"] == agent["reported_model"] == API_MODEL and agent["model_identity_confidence"] == "provider-reported"
    assert agent["served_model_switches"] == 0, run_dir.name
    source = solver["source"]  # tagged run worktree, clean
    assert source["harness"]["describe"] == TAG and source["harness"]["commit"] == COMMIT, run_dir.name
    assert not source["harness"]["dirty"] and not source["dirty"] and not source["allow_dirty"], run_dir.name
    assert solver["task_hash"] == lock[task], run_dir.name
    audit = solver["integrity_audit"]
    assert audit["web"]["verdict"] == "no_web" and not audit["contaminated"] and not audit["web"]["contaminated"], run_dir.name
    fs = audit["filesystem"]
    assert fs["benchmark_data_paths"] == [] and fs["answer_key_paths"] == [] and not fs["contaminated"], run_dir.name
    # Muse Code keeps its own session store and scratch files in a per-run temporary folder outside the workspace; nothing else is touched.
    assert fs["verdict"] == "out_of_workspace" and all("/vb-muse-session-" in p for p in fs["out_of_workspace_paths"]), run_dir.name
    assert (run_dir / "tool-calls.jsonl").is_file(), run_dir.name
    timeout = (effort, task) in TIMEOUTS
    if timeout:
        assert not solver["finished"] and solver["scores"]["budget_exceeded"] and solver["duration_s"] >= TIMEOUT_S - 5, run_dir.name
        assert solver["scores"]["functional"] == 0.0 and solver["scores"]["quality"] is None and solver["scores"]["security"] is None
        assert agent["subtype"] == "no-terminal-event", run_dir.name
    else:
        assert solver["finished"] and solver["duration_s"] < TIMEOUT_S and not solver["scores"].get("budget_exceeded"), run_dir.name
        assert agent["subtype"] == "completed", run_dir.name
    data, tokens = muse_usage(run_dir), solver["tokens"]
    assert (data["input_tokens"], data["cached_tokens"], data["output_tokens"], data["reasoning_tokens"]) == (
        tokens["prompt"], tokens["cached_input"], tokens["completion"], tokens["reasoning_output"]), run_dir.name
    assert solver["total_tokens"] == tokens["total"] == tokens["prompt"] + tokens["completion"], run_dir.name
    # The sweep stamped each run's cost at run time from the same usage and rates; recompute it.
    assert abs(priced(data) - solver["cost_usd"]) < 1e-5 and solver["economics"]["api_equivalent_cost_usd"] == solver["cost_usd"], run_dir.name
    assert solver["economics"]["cli_reported_cost_usd"] is None and solver["cost_detail"]["cache_pricing_applied"], run_dir.name
    hidden = (solver.get("verifier") or {}).get("fail_to_pass")
    assert bool(hidden) != timeout, run_dir.name
    return solver, {
        "solver_cli_version": CLI_VERSION, "solver_binary_sha256": CLI_BINARY_SHA, "source_tag": TAG, "task_hash": solver["task_hash"],
        "requested_model": API_MODEL, "reported_model": API_MODEL, "requested_effort": provider, "model_identity": "provider-reported",
        "integrity_audit": {"web": "no_web", "benchmark_data_paths": 0, "answer_key_paths": 0, "contaminated": False,
                            "outside_workspace": "Muse Code's own per-run session folder only"},
        "hidden_behaviours_fixed": sum(1 for v in hidden.values() if v) if hidden else 0,
        "hidden_behaviours": len(hidden) if hidden else None,
        "model_calls": data["calls"],
        "raw_tokens": solver["total_tokens"],
        "token_usage": {"input_tokens": tokens["prompt"], "cached_input_tokens": tokens["cached_input"],
                        "uncached_input_tokens": tokens["prompt"] - tokens["cached_input"], "output_tokens": tokens["completion"],
                        "reasoning_output_tokens": tokens["reasoning_output"]},
        "estimated_usd": solver["cost_usd"],
    }


def call_records(out):
    """Operator markers, recoveries, counted calls and second attempts under calls/."""
    def key(p):
        return (p.parents[1].parent.name, p.parents[1].name, p.parent.name)
    invalid = {key(p): read(p) for p in (out / "calls").glob(f"*/*/*/{INVALID_MARKER}")}
    assert not list((out / "calls").glob("*/*/*/operator-invalid.superseded.json"))
    recoveries = {}
    for p in (out / "calls").glob("*/*/*/selected.json"):
        selected = read(p)
        if "operator_recovery" in selected:
            recoveries[key(p)] = selected["operator_recovery"]
    counts = {p: {s: sum(1 for d in (out / "calls" / p / s).iterdir() if d.is_dir())
                  for s in ("calibration", "primary", "repeat", "pairwise", "probe", "match")} for p in PANELS}
    retried = {p: [d for d in (out / "calls" / p).glob("*/*") if len(list(d.glob("attempt-*.json"))) > 1] for p in PANELS}
    causes = {}
    for p, dirs in retried.items():
        found = Counter()
        for d in dirs:
            attempts = sorted(d.glob("attempt-*.json"))
            first, last = read(attempts[0]), read(attempts[-1])
            call = (p, d.parent.name, d.name)
            # A Grok attempt is filed as failed for the provider's display rename, which the wrapper then accepts into selected.json.
            accepted = last.get("status") == "complete" or last.get("error") == f"Judge model changed: {DISPLAY_REPORTED}"
            assert len(attempts) == 2 and first["status"] == "failed", d
            # Either the second attempt was valid, a frozen rule recovered the call, or the call carries an operator marker.
            assert (d / "selected.json").is_file() and (accepted or call in recoveries) or call in invalid, d
            error = first["error"]
            found["JSON syntax error" if error.startswith("Expecting ") else error] += 1
        causes[p] = dict(found)
    retries = {p: len(v) for p, v in retried.items()}
    completed = sorted(t for t in (read(p).get("completed_at") for p in (out / "calls").glob("*/*/*/attempt-*.json")) if t)
    return invalid, recoveries, counts, retries, causes, completed


def main():  # noqa: PLR0912, PLR0915, one linear export
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--harness-root", type=Path, default=SITE.parent / "VulcanBench")
    parser.add_argument("--judging", type=Path, required=True, help="the runs-code-quality-maintenance-v3.36 directory")
    args = parser.parse_args()
    root = args.harness_root.resolve()
    out = args.judging.resolve()
    lock = read(root / LOCK)["tasks"]
    results = root / RESULTS
    summary, protocol = read(out / "summary.json"), read(out / "protocol.json")
    manifest = {r["id"]: r for r in read(out / "private-manifest.json")}
    comparison_path = results / "comparison.json"
    comparison = read(comparison_path)

    # The round: one protocol, both judges passing, 113 of 114 submissions published, every binding hash intact.
    assert summary["protocol"] == protocol["id"] == PROTOCOL_ID
    assert summary["passing_panels"] == list(PANELS) and summary["failed_panels"] == []
    assert summary["expected_submissions"] == len(manifest) == len(summary["rows"]) == 114
    assert summary["fallback_reviews"] == {p: 0 for p in PANELS} and summary["self_preference"] == {}
    assert not summary["human_calibrated"] and not summary["humans_involved"]
    # The summary is not marked ready only because of its strict count: exactly one row is unpublished, the one whose
    # Grok probe folder carries the operator marker.
    unpublished = {r["id"] for r in summary["rows"] if not r.get("published")}
    assert unpublished == set(UNPUBLISHED) and not summary["ready_for_publication"], unpublished
    assert summary["published_submissions"] == 113 == summary["expected_submissions"] - len(unpublished)
    assert {i: (manifest[i]["effort"], manifest[i]["task"]) for i in UNPUBLISHED} == UNPUBLISHED
    assert {i: (manifest[i]["effort"], manifest[i]["task"]) for i in ONE_PANEL} == ONE_PANEL
    assert protocol["source_comparison_sha256"] == digest(comparison_path)
    assert protocol["manifest_sha256"] == digest(out / "private-manifest.json")
    assert protocol["scored_siblings"] == {} and protocol["sensitivity_panels"] == {}
    cells = {f"{MODEL}/{e}": 23 - sum(1 for t in TIMEOUTS if t[0] == e) for e in EFFORTS}
    assert comparison["cells"] == protocol["population"]["cells"] == cells
    assert comparison["missing"] == protocol["population"]["missing"] == []
    assert comparison["excluded"] == protocol["population"]["excluded"]
    assert {(x["effort"], x["task"]) for x in comparison["excluded"]} == TIMEOUTS and len(comparison["excluded"]) == len(TIMEOUTS)
    assert all(x["reason"].startswith("Incomplete source run: ") and not x["finished"] for x in comparison["excluded"])
    assert comparison["levels"] == {MODEL: list(EFFORTS)} and len(comparison["rows"]) == 114
    record_by_run = {r["run_id"]: r for r in comparison["rows"]}

    # The judges: Sol in the v3.27 seat as published, Grok 4.6 on the v3.24 settings and Cursor pin as published.
    assert set(protocol["reviewers"]) == set(PANELS)
    sol, grok = protocol["reviewers"]["sol"], protocol["reviewers"]["grok"]
    assert (sol["model"], sol["effort"], sol["codex_version"], sol["lab"]) == ("gpt-6.1-sol", "medium", CODEX_VERSION, "OpenAI")
    assert sol["neutrality"] == "neutral for Meta submissions"
    public_reviewers = {"sol": {k: v for k, v in sol.items() if k not in ("codex", "native_binary")},
                        "grok": {k: v for k, v in grok.items() if k not in ("muse", "cursor", "zcode", "claude", "codex")}}
    v324, v327 = read(V324_PROTOCOLS), read(V327_PROTOCOLS)
    for key in ("rubric", "system", "pair_instruction", "probe_instruction", "match_instruction", "schemas", "seed", "repeats",
                "gate_allowance", "weights", "invalid_response_retries", "control_source_hashes"):
        assert protocol[key] == v324[key] == v327[key], key
    for key in ("model", "effort", "codex_version", "binary_sha256", "timeout", "prompt_delivery", "system_prompt", "identity"):
        assert sol[key] == v327["scored_panel"]["sol"][key], key
    assert public_reviewers["grok"] == v324["scored_panel"]["grok"]
    pins = protocol["judge_pins"]
    assert {v: s["sha256"] for v, s in pins["settings_sources"].items()} == ORIGINAL_PROTOCOLS
    recovered_checked = True
    for version, sha in ORIGINAL_PROTOCOLS.items():
        original = root / f"docs/judging/recovered/code-quality-maintenance-{version}-protocol.json"
        assert digest(original) == sha, version
        assert {k: v for k, v in read(original)["reviewers"]["grok"].items() if k not in ("muse", "cursor")} == public_reviewers["grok"]
    codex = pins["codex"]
    assert codex["version"] == CODEX_VERSION and codex["launcher"]["sha256"] == sol["binary_sha256"] == CODEX_LAUNCHER_SHA
    assert codex["native"]["sha256"] == sol["native_binary_sha256"] == CODEX_NATIVE_SHA
    cursor_pin = pins["cursor_version"]
    assert cursor_pin["version"] == CURSOR_VERSION and cursor_pin["digest"] == CURSOR_DIGEST
    assert Path(cursor_pin["directory"]).name == CURSOR_VERSION and cursor_pin["same_as"] == "code-quality-maintenance-v3.24"
    assert protocol["binaries"][cursor_pin["launcher"]]["sha256"] == CURSOR_LAUNCHER_SHA
    assert cursor_pin["shared_link_points_to"].split("/")[-2] == CURSOR_SELF_UPDATED
    cursor_rechecked = False
    if (CURSOR_VERSIONS_DIR / CURSOR_VERSION).is_dir():
        assert cursor_version_digest(CURSOR_VERSIONS_DIR / CURSOR_VERSION) == CURSOR_DIGEST
        cursor_rechecked = True

    # Operator records: two live markers (Grok's primary review of submission-011, by the frozen rule, and Grok's probe of
    # submission-109, by hand), twelve recoveries by frozen rules, and two quota-stopped calls that resumed.
    invalid, recoveries, counts, retries, causes, completed = call_records(out)
    assert set(invalid) == {("grok", "primary", i) for i in ONE_PANEL} | {("grok", "probe", i) for i in UNPUBLISHED}, set(invalid)
    primary_marker = invalid["grok", "primary", "submission-011"]
    assert primary_marker["rule"] == "invalidate_unrecoverable_primary" and primary_marker["malformed_attempts"] == {}
    assert primary_marker["owner_decision"] == "2026-09-23 (v3.14 precedent)" and set(primary_marker["unsupported_excerpts"]) == {"1", "2"}
    assert not (out / "calls/grok/primary/submission-011/selected.json").exists()
    probe_marker = invalid["grok", "probe", "submission-109"]
    assert "rule" not in probe_marker and probe_marker["applied_by"].startswith("operator, by hand, 2026-12-14")
    assert set(probe_marker["malformed_attempts"]) == {"1", "2"} and probe_marker["malformed_attempts"]["1"].startswith("Expecting ")
    assert probe_marker["malformed_attempts"]["2"].startswith("Extra data") and set(probe_marker["unsupported_excerpts"]) == {"2"}
    assert not (out / "calls/grok/probe/submission-109/selected.json").exists()
    assert not (out / "calls/grok/match/submission-109").exists()
    by_method = Counter((k[0], k[1], v["method"]) for k, v in recoveries.items())
    assert by_method == {("sol", "match", INDEX_METHOD): INDEX_RECOVERIES, ("grok", "primary", REWRAP_METHOD): 1}, by_method
    assert recoveries[REWRAP_RECOVERY]["method"] == REWRAP_METHOD
    quota_dirs = {tuple(d.relative_to(out / "calls").parts[:3]): d for d in (out / "calls").glob("*/*/*/quota-stops")}
    assert set(quota_dirs) == set(QUOTA_CALLS), set(quota_dirs)
    quota_notes = {k: sorted(d.glob("*-note.json")) for k, d in quota_dirs.items()}
    assert all(len(v) == 1 for v in quota_notes.values()) and all((out / "calls" / "/".join(k) / "selected.json").is_file() for k in quota_dirs)
    assert "429" in read(quota_notes["sol", "match", "submission-070"][0])["finding"]
    grok_calls = [read(q) for q in (out / "calls/grok").glob("*/*/selected.json")]
    assert {c["model_reported"] for c in grok_calls} == {DISPLAY_REPORTED} and grok["display_name"] == DISPLAY_FROZEN
    # Every selected Grok call records the accepted rename, except the one review the excerpt rule recovered, which records that recovery.
    renamed = sum("label renamed by the provider" in json.dumps(c.get("operator_review")) for c in grok_calls)
    assert renamed == DISPLAY_RENAMES == len(grok_calls) - 1 and "operator_review" not in read(
        out / "calls" / "/".join(REWRAP_RECOVERY) / "selected.json")
    expected_counts = {p: {"calibration": 80, "primary": 114, "repeat": 5, "pairwise": 10, "probe": 114, "match": 114} for p in PANELS}
    expected_counts["grok"]["match"] = 113  # no match call follows an invalid probe
    assert counts == expected_counts, counts
    assert retries == RETRIES and causes == RETRY_CAUSES, (retries, causes)
    assert not (out / "reconstruction").exists()

    # Every solver summary in the sweep folder: 115, 23 per level, no orphan attempt folder; plus the one attempt the host's
    # sleep broke, which holds no summary and is kept apart with its operator note.
    sweep = root / SWEEP
    found = {}
    for p in sorted(sweep.glob("*/legacy-*/summary.json")):
        effort = p.parent.parent.name
        assert effort in EFFORTS, p
        key = (effort, read(p)["task_id"])
        assert key not in found, key
        found[key] = p.parent
    assert len(found) == 115 and Counter(e for e, _ in found) == {e: 23 for e in EFFORTS}
    assert not [p for p in sweep.glob("*/legacy-*") if p.is_dir() and not (p / "summary.json").exists()]
    assert {d.name for d in found.values()} == set(record_by_run) | {x["run_id"] for x in comparison["excluded"]}
    aborted = sorted(p.name for p in (sweep / "infra-aborted").iterdir() if p.is_dir())
    assert aborted == [Path(HOST_SLEEP).name] and not (sweep / HOST_SLEEP / "summary.json").exists()
    assert (sweep / HOST_SLEEP / "OPERATOR-NOTE.txt").is_file()
    sweep_protocol = read(sweep / "protocol.json")
    assert (sweep_protocol["model"], sweep_protocol["contributor_mode"], sweep_protocol["harness_version"]) == (SOLVER, "off", CLI_VERSION)
    assert sweep_protocol["binary_sha256"] == CLI_BINARY_SHA and sweep_protocol["levels"] == list(EFFORTS)
    assert sweep_protocol["task_hashes"] == lock and sweep_protocol["reminder_observer_models"] == []
    launcher, log = (root / LAUNCHER).read_text(), (root / SWEEP_LOG).read_text()
    assert API_MODEL in launcher
    assert log.count(f"START 2026-12-10 18:01:02 at {TAG}") == 1 and log.count(f"START 2026-12-12 10:23:47 at {TAG}") == 1
    assert log.count(" START ") == 2 and '"state": "complete", "completed": 115' in log and "state=complete" in log
    DEST.mkdir(parents=True, exist_ok=True)

    facts_by_key, behaviours = {}, {}
    for key, run_dir in found.items():
        solver, facts = solver_facts(run_dir, *key, lock)
        facts_by_key[key] = (solver, facts, run_dir)
        if facts["hidden_behaviours"] is not None:
            assert behaviours.setdefault(key[1], facts["hidden_behaviours"]) == facts["hidden_behaviours"]
    for key in TIMEOUTS:  # no verifier ran before the bound: the task's behaviour count comes from its other levels, none fixed
        facts_by_key[key][1]["hidden_behaviours"] = behaviours[key[1]]

    rows = []
    for entry in summary["rows"]:
        run = manifest[entry["id"]]
        key = (run["effort"], run["task"])
        assert run["model"] == entry["model"] == MODEL and run["effort"] == entry["effort"] and run["task"] == entry["task"]
        assert not run.get("fallback") and not entry["fallback"] and run["solver_cli_version"] == CLI_VERSION and key not in TIMEOUTS
        solver, facts, run_dir = facts_by_key[key]
        assert run_dir.name == run["run_id"] and digest(run_dir / "summary.json") == run["source_hashes"]["summary"], run["run_id"]
        receipt = run["solver_receipt"]
        assert receipt["raw_tokens"] == facts["raw_tokens"] == run["reported_tokens"], run["run_id"]
        assert receipt["usage"] == {k: facts["token_usage"][k] for k in ("cached_input_tokens", "input_tokens", "output_tokens",
                                                                        "reasoning_output_tokens")}, run["run_id"]
        assert receipt["stream_sha256"] == digest(run_dir / "cli-agent-stream.jsonl"), run["run_id"]
        assert run["duration_s"] == solver["duration_s"] and run["api_equivalent_cost_usd"] == solver["cost_usd"]
        assert (run["functional"], run["quality"], run["security"]) == (solver["scores"]["functional"], solver["scores"]["quality"],
                                                                         solver["scores"]["security"])
        record = record_by_run[run["run_id"]]
        assert {k: v for k, v in record.items() if k != "source_directory"} == {k: v for k, v in run.items() if k in record and k != "source_directory"}
        panels = entry["panels"]
        assert not any(panels[p]["reviewer_fallback"] for p in PANELS)
        valid = [p for p in PANELS if panels[p]["l1"] is not None]
        assert valid == (["sol"] if entry["id"] in ONE_PANEL else list(PANELS)), entry["id"]

        def panel_record(p, note=None, panels=panels, valid=valid):
            reviewed = panels[p]["l1"] if p in valid else None
            record = {"readability": reviewed and reviewed["readability"], "maintainability": reviewed and reviewed["maintainability"],
                      "reviewed_score": reviewed and reviewed["score"], "intent_recovery": panels[p]["l2"] if p in valid else None,
                      "scored_quirks": panels[p]["l2_denominator"], "reviewer_fallback": False}
            return record | ({"invalid": note} if note else {})

        if entry["id"] in UNPUBLISHED:
            assert panels["grok"]["l2"] is None and panels["grok"]["l2_denominator"] > 0 and panels["sol"]["l2"] is not None, entry["id"]
            assert entry.get("published") is None and run["functional"] == 1, entry["id"]
            l1 = l2 = code_quality = combined_33 = combined_20 = redistributed = None
            single = {p: None for p in PANELS}
            scored, judged, timeouts_zero = [], UNPUBLISHED_NOTE, None
            panel_records = {"sol": panel_record("sol"),
                             "grok": panel_record("grok", "intent probe has no valid response (marked invalid by the operator, by hand)")}
        else:
            assert all((panels[p]["l2"] is None) == (panels[p]["l2_denominator"] == 0) for p in PANELS), entry["id"]
            published = entry["published"]
            l1 = statistics.mean(panels[p]["l1"]["score"] for p in valid)
            intents = [panels[p]["l2"] for p in valid if panels[p]["l2"] is not None]
            assert len(intents) in (0, len(valid)), entry["id"]
            l2 = statistics.mean(intents) if intents else None
            redistributed = l2 is None
            assert published["l2_redistributed"] == redistributed == (len(run["passed_families"]) == 0), entry["id"]
            assert abs(l1 - published["l1"]) < 1e-9 and (l2 is None and published["l2"] is None or abs(l2 - published["l2"]) < 1e-9)
            code_quality = code_quality_of(l1, l2)
            assert abs(code_quality - published["code_quality"]) < 1e-9, run["run_id"]
            combined_33 = composite(run, code_quality, WEIGHTS["code_quality"])
            combined_20 = composite(run, code_quality, 0.20)
            assert abs(combined_33 - published["composite_v3"]) < 1e-9 and abs(combined_20 - published["composite_v2_profile"]) < 1e-9
            single = {p: composite(run, code_quality_of(panels[p]["l1"]["score"], panels[p]["l2"]), WEIGHTS["code_quality"])
                      if p in valid else None for p in PANELS}
            scored, judged, timeouts_zero = valid, "published", combined_33
            panel_records = {p: panel_record(p, None if p in valid else "primary review has no valid response "
                                             "(invalidate_unrecoverable_primary); intent probe not counted") for p in PANELS}
        rows.append({
            "model": MODEL, "effort": run["effort"], "task": run["task"], "run_id": run["run_id"], "finished": True,
            "judged_under": PROTOCOL_ID, "judged": judged, "status": "judged" if judged == "published" else "unpublished",
            "scored_panels": scored, "one_panel_note": ONE_PANEL_NOTE if entry["id"] in ONE_PANEL else None,
            "functional": run["functional"], "automated_quality": run["quality"], "security": run["security"],
            "reviewed_score": l1, "intent_recovery": l2, "intent_recovery_redistributed": redistributed, "code_quality": code_quality,
            "combined_33": combined_33, "combined_timeouts_zero": timeouts_zero, "combined_20_profile": combined_20,
            "combined_single_judge": single, "panels": panel_records,
            "operator_recovery": next((v["method"] for k, v in recoveries.items() if k[2] == entry["id"]), None),
            "passed_quirk_families": len(run["passed_families"]),
            "duration_s": run["duration_s"], "started_at": run["started_at"], "finished_at": run["finished_at"],
            "evidence_sha256": run["evidence_sha256"], **facts,
        })
    for key in sorted(TIMEOUTS):
        solver, facts, run_dir = facts_by_key[key]
        (ex,) = [x for x in comparison["excluded"] if (x["effort"], x["task"]) == key]
        assert run_dir.name == ex["run_id"] and abs(solver["duration_s"] - ex["duration_s"]) < 1e-6 and ex["functional"] == 0.0
        rows.append({
            "model": MODEL, "effort": key[0], "task": key[1], "run_id": run_dir.name, "finished": False, "judged_under": None,
            "judged": TIMEOUT_NOTE, "status": "timeout", "scored_panels": [], "one_panel_note": None, "functional": 0.0,
            "automated_quality": None, "security": None, "reviewed_score": None, "intent_recovery": None,
            "intent_recovery_redistributed": None, "code_quality": None, "combined_33": None, "combined_timeouts_zero": 0.0,
            "combined_20_profile": None, "combined_single_judge": None, "panels": None, "operator_recovery": None,
            "passed_quirk_families": None, "duration_s": solver["duration_s"], "started_at": solver["started_at"],
            "finished_at": solver["finished_at"], "evidence_sha256": None, **facts,
        })
    rows.sort(key=lambda r: (EFFORTS.index(r["effort"]), r["task"]))
    assert len(rows) == 115 and {(r["effort"], r["task"]) for r in rows} == set(found)
    assert Counter(r["status"] for r in rows) == {"judged": 113, "unpublished": 1, "timeout": 1}
    redistributed_total = sum(bool(r["intent_recovery_redistributed"]) for r in rows)

    save("runs.json", {
        "runs": len(rows), "published": 113, "unpublished": 1, "timeouts": 1, "weights": WEIGHTS, "code_quality_split": SPLIT_WITHOUT_L3,
        "judges": JUDGES,
        "judged_rule": "Code quality is the equal mean of both judges, except Extra-high tallycore, which is scored from GPT-6.1 Sol "
                       "alone because Grok 4.6's primary review of it has no valid response; scored_panels lists the judges that "
                       "count for each run. Status is judged, unpublished or timeout.",
        "timeouts_rule": "combined_timeouts_zero is the combined score with the timed-out run counted as 0 (harness DECISIONS.md "
                         "2026-09-28); for a judged run it equals combined_33, and for the unpublished run it is empty",
        "unpublished_rule": "Grok 4.6's intent probe of Max codeccore has no valid response (one reply not valid JSON, the other with "
                            "a stray closing brace and a quoted line the code does not contain). No frozen rule covers that pair, so "
                            "the operator marked the call invalid by hand on the v3.32 precedent, and the frozen summary publishes "
                            "no Code quality score for a submission whose probe is invalid. The run passed its task and counts in "
                            "tasks passed, minutes, tokens and cost.",
        "one_panel_rule": "one_panel_note marks the one run scored from a single judge: Grok 4.6's primary review of Extra-high "
                          "tallycore quoted code the submission does not contain on both attempts and was marked invalid under "
                          "invalidate_unrecoverable_primary (owner precedent 2026-09-23)",
        "single_judge_rule": "combined_single_judge recomputes the combined score with Code quality from one judge's reviewed score and "
                             "intent recovery alone; it is a sensitivity figure, not the published score",
        "intent_recovery_rule": "When a submission passed no quirk family, intent recovery has no denominator and its 9 points move to the "
                                f"reviewed score for that submission (intent_recovery_redistributed); {redistributed_total} Ember runs "
                                "needed it",
        "hidden_behaviour_fields": "hidden_behaviours counts the task's fail-to-pass hidden tests; hidden_behaviours_fixed counts those "
                                   "the run passed (none for the timeout, where no verifier ran)",
        "cost_fields": {"estimated_usd": "API-equivalent at the published list rates, stamped by the sweep at run time and recomputed "
                                         "from Muse Code's usage record with cached input at the cache-read rate; the runs used a "
                                         "subscription sign-in, so nothing was billed per token"},
        "token_fields": {"raw_tokens": "Muse Code raw total: input (cached included) plus output",
                         "token_usage.reasoning_output_tokens": "the part of output Muse Code reports as reasoning",
                         "model_calls": "model calls the main agent made in the run; Muse Code's own goal-reminder observer and context-compaction "
                                        "calls are metered apart in its session log and are not counted here or in the token fields"},
        "model_identity": "provider-reported: Muse Code reports the model it served, and every run reports muse-ember-1.1",
        "discarded_attempts": [{
            "effort": "medium", "task": "legacy-lodgecore-binary-parity", "scored": False,
            "note": "the host went to sleep 2 hours 35 minutes into this attempt (2026-12-11); it wrote no summary, is kept unscored, "
                    "and the task was rerun from the same tag and protocol. The rerun is the Medium lodgecore row, which timed out."}],
        "rows": rows})

    def fmt(value, digits=4):
        return "" if value is None else f"{value:.{digits}f}"

    def pct(value):
        return "" if value is None else f"{100 * value:.2f}"

    with (DEST / "runs.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["model", "effort", "task", "run_id", "status", "judged_under", "combined_33", "combined_timeouts_zero",
                         "combined_20_profile", "combined_sol_only", "combined_grok_only", "functional_pct", "automated_quality_pct",
                         "security_pct", "hidden_behaviours_fixed", "hidden_behaviours", "code_quality", "reviewed_score", "intent_recovery",
                         "intent_recovery_redistributed", "sol_reviewed", "sol_readability", "sol_maintainability", "sol_intent_recovery",
                         "grok_reviewed", "grok_readability", "grok_maintainability", "grok_intent_recovery", "passed_quirk_families",
                         "scored_panels", "finished", "duration_s", "raw_tokens", "cached_input_tokens", "output_tokens",
                         "reasoning_output_tokens", "model_calls", "estimated_usd", "started_at", "finished_at", "solver_cli_version",
                         "task_hash", "evidence_sha256"])
        for r in rows:
            single, panel, u = r["combined_single_judge"] or {}, r["panels"] or {}, r["token_usage"]
            writer.writerow([NAMES[MODEL], r["effort"], r["task"], r["run_id"], r["status"], r["judged_under"] or "", fmt(r["combined_33"]),
                             fmt(r["combined_timeouts_zero"]), fmt(r["combined_20_profile"]), fmt(single.get("sol")), fmt(single.get("grok")),
                             pct(r["functional"]), pct(r["automated_quality"]), pct(r["security"]), r["hidden_behaviours_fixed"],
                             r["hidden_behaviours"], fmt(r["code_quality"]), fmt(r["reviewed_score"]), fmt(r["intent_recovery"]),
                             "" if r["intent_recovery_redistributed"] is None else r["intent_recovery_redistributed"],
                             *[fmt(panel[p][k]) if panel else "" for p in PANELS
                               for k in ("reviewed_score", "readability", "maintainability", "intent_recovery")],
                             "" if r["passed_quirk_families"] is None else r["passed_quirk_families"], "+".join(r["scored_panels"]),
                             r["finished"], r["duration_s"], r["raw_tokens"], u["cached_input_tokens"], u["output_tokens"],
                             u["reasoning_output_tokens"], r["model_calls"], fmt(r["estimated_usd"], 6), r["started_at"], r["finished_at"],
                             r["solver_cli_version"], r["task_hash"], r["evidence_sha256"] or ""])

    tables = {}
    for stem in CARDS:
        with (results / f"{stem}-efforts.csv").open(newline="") as source:
            tables[stem] = list(csv.DictReader(source))

    def panel_mean(r, key):
        return statistics.mean(r["panels"][p][key] for p in r["scored_panels"])

    groups = []
    for effort in EFFORTS:
        rs = [r for r in rows if r["effort"] == effort]
        judged = [r for r in rs if r["judged"] == "published"]
        assert len(rs) == 23
        g = {
            "model": MODEL, "effort": effort, "n": len(judged), "runs": len(rs), "timeouts": sum(r["status"] == "timeout" for r in rs),
            "timeout_tasks": sorted(r["task"] for r in rs if r["status"] == "timeout"),
            "unpublished_runs": sum(r["status"] == "unpublished" for r in rs),
            "unpublished_tasks": sorted(r["task"] for r in rs if r["status"] == "unpublished"),
            "combined_33": mean_se(r["combined_33"] for r in judged),
            # Judged runs plus timeouts as 0; the unpublished run is a judging gap, not a failure, and is left out.
            "combined_timeouts_zero": mean_se(r["combined_timeouts_zero"] for r in rs if r["combined_timeouts_zero"] is not None),
            "combined_20_profile": mean_se(r["combined_20_profile"] for r in judged),
            "combined_single_judge": {p: mean_se(r["combined_single_judge"][p] for r in judged if r["combined_single_judge"][p] is not None)
                                      for p in PANELS},
            "one_panel_runs": sum(1 for r in judged if r["scored_panels"] != list(PANELS)),
            "code_quality": mean_se(r["code_quality"] for r in judged), "reviewed_score": mean_se(r["reviewed_score"] for r in judged),
            "intent_recovery": mean_se(r["intent_recovery"] for r in judged if r["intent_recovery"] is not None),
            "intent_recovery_redistributed_runs": sum(r["intent_recovery_redistributed"] for r in judged),
            "readability": mean_se(panel_mean(r, "readability") for r in judged),
            "maintainability": mean_se(panel_mean(r, "maintainability") for r in judged),
            "by_panel": {p: mean_se(r["panels"][p]["reviewed_score"] for r in judged if p in r["scored_panels"]) for p in PANELS},
            "functional": mean_se(100 * r["functional"] for r in judged), "functional_all_runs": mean_se(100 * r["functional"] for r in rs),
            "automated_quality": mean_se(100 * r["automated_quality"] for r in judged), "security": mean_se(100 * r["security"] for r in judged),
            # passed counts judged runs; passed_all_runs counts all 23 and is the one to read.
            "passed": sum(r["functional"] == 1 for r in judged), "passed_all_runs": sum(r["functional"] == 1 for r in rs),
            "hidden_behaviours_fixed": sum(r["hidden_behaviours_fixed"] for r in rs), "hidden_behaviours": sum(r["hidden_behaviours"] for r in rs),
            # Runtime, tokens and cost are facts of the sweep and cover every run, the timeout and the unpublished run included.
            "minutes": mean_se(r["duration_s"] / 60 for r in rs), "minutes_median": statistics.median(r["duration_s"] / 60 for r in rs),
            "priced_runs": len(rs), "cli_versions": {CLI_VERSION: len(rs)},
            "raw_tokens": mean_se(r["raw_tokens"] for r in rs), "raw_tokens_total": sum(r["raw_tokens"] for r in rs),
            "output_tokens": mean_se(r["token_usage"]["output_tokens"] for r in rs),
            "reasoning_output_tokens": mean_se(r["token_usage"]["reasoning_output_tokens"] for r in rs),
            "reasoning_output_tokens_median": statistics.median(r["token_usage"]["reasoning_output_tokens"] for r in rs),
            "cached_input_share": mean_se(r["token_usage"]["cached_input_tokens"] / r["token_usage"]["input_tokens"] for r in rs),
            "model_calls": mean_se(r["model_calls"] for r in rs),
            "usd": mean_se(r["estimated_usd"] for r in rs), "usd_total": sum(r["estimated_usd"] for r in rs),
        }
        # The round's own summary aggregates this level; it must match exactly.
        entry = summary["groups"][f"{MODEL}/{effort}"]
        assert g["n"] == entry["n"] == entry["composite_v3"]["n"] and g["intent_recovery_redistributed_runs"] == entry["l2_redistributed"]
        for field, key in (("combined_33", "composite_v3"), ("code_quality", "code_quality"), ("reviewed_score", "l1"), ("intent_recovery", "l2")):
            assert g[field]["n"] == entry[key]["n"], (effort, field)
            assert abs(g[field]["mean"] - entry[key]["mean"]) < 1e-9 and abs(g[field]["se"] - entry[key]["se"]) < 1e-9, (effort, field)
        for p in PANELS:
            assert g["by_panel"][p]["n"] == entry["by_panel"][p]["n"], (effort, p)
            assert abs(g["by_panel"][p]["mean"] - entry["by_panel"][p]["mean"]) < 1e-9 and abs(g["by_panel"][p]["se"] - entry["by_panel"][p]["se"]) < 1e-9
        # Both harness cards' per-level tables carry the same figures.
        for stem, table in tables.items():
            (t,) = [r for r in table if r["model"] == CARD_MODEL and r["effort"] == effort]
            assert (int(t["n"]), int(t["judged"]), int(t["passed"]), t["protocol"]) == (g["runs"], g["n"], g["passed_all_runs"], PROTOCOL_ID), (stem, effort)
            for column, value in (("combined", g["combined_33"]["mean"]), ("combined_se", g["combined_33"]["se"]),
                                  ("code_quality", g["code_quality"]["mean"]), ("minutes", g["minutes"]["mean"]),
                                  ("usd_per_task", g["usd"]["mean"])):
                assert abs(float(t[column]) - value) <= 5e-5, (stem, effort, column)
        groups.append(g)
    FINAL_CHECKS(groups)
    best_level = max(groups, key=lambda g: g["combined_timeouts_zero"]["mean"])["effort"]
    save("groups.json", groups)

    with SCORES.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["model", "effort", "n", "runs", "timeouts", "unpublished_runs", "combined_33", "combined_33_se",
                         "combined_timeouts_zero", "combined_20_profile", "combined_sol_only", "combined_grok_only", "code_quality",
                         "code_quality_se", "reviewed_score", "intent_recovery", "intent_recovery_redistributed_runs", "readability",
                         "maintainability", "sol_reviewed", "grok_reviewed", "functional_all_runs", "automated_quality", "security",
                         "passed_of_23", "hidden_behaviours_fixed", "hidden_behaviours", "mean_minutes", "mean_minutes_se", "median_minutes",
                         "mean_raw_tokens", "mean_output_tokens", "mean_reasoning_tokens", "mean_usd", "total_usd", "cli_version"])
        for g in groups:
            writer.writerow([NAMES[g["model"]], g["effort"], g["n"], g["runs"], g["timeouts"], g["unpublished_runs"],
                             f'{g["combined_33"]["mean"]:.4f}', f'{g["combined_33"]["se"]:.4f}', f'{g["combined_timeouts_zero"]["mean"]:.4f}',
                             f'{g["combined_20_profile"]["mean"]:.4f}', f'{g["combined_single_judge"]["sol"]["mean"]:.4f}',
                             f'{g["combined_single_judge"]["grok"]["mean"]:.4f}', f'{g["code_quality"]["mean"]:.4f}',
                             f'{g["code_quality"]["se"]:.4f}', f'{g["reviewed_score"]["mean"]:.4f}', f'{g["intent_recovery"]["mean"]:.4f}',
                             g["intent_recovery_redistributed_runs"], f'{g["readability"]["mean"]:.4f}', f'{g["maintainability"]["mean"]:.4f}',
                             f'{g["by_panel"]["sol"]["mean"]:.4f}', f'{g["by_panel"]["grok"]["mean"]:.4f}',
                             f'{g["functional_all_runs"]["mean"]:.4f}', f'{g["automated_quality"]["mean"]:.4f}', f'{g["security"]["mean"]:.4f}',
                             g["passed_all_runs"], g["hidden_behaviours_fixed"], g["hidden_behaviours"], f'{g["minutes"]["mean"]:.4f}',
                             f'{g["minutes"]["se"]:.4f}', f'{g["minutes_median"]:.4f}', f'{g["raw_tokens"]["mean"]:.1f}',
                             f'{g["output_tokens"]["mean"]:.1f}', f'{g["reasoning_output_tokens"]["mean"]:.1f}', f'{g["usd"]["mean"]:.6f}',
                             f'{g["usd_total"]:.6f}', CLI_VERSION])

    totals = {MODEL: {"runs": len(rows), "usd": sum(r["estimated_usd"] for r in rows), "raw_tokens": sum(r["raw_tokens"] for r in rows),
                      "solver_hours": sum(r["duration_s"] for r in rows) / 3600}}
    save("economics.json", {
        "scope": "Solver inference only, API-equivalent at list rates; the model ran on a Muse Code subscription sign-in, so these are "
                 "estimates, not bills. Judging, the attempt set aside after the host slept and local infrastructure are excluded. "
                 "Every scored run is priced, the timeout included.",
        "pricing_verified": PRICING_VERIFIED,
        "sources": {"harness_price_table": "harness DECISIONS.md, 2026-12-10 entry (Meta's list price for Muse Ember 1.1)"},
        "rates_per_million": RATES_PER_MILLION,
        "plan": "Muse Code High Usage (subscription sign-in), Standard mode",
        "groups": [{"model": g["model"], "effort": g["effort"], "n": g["runs"], "usd": g["usd"], "usd_total": g["usd_total"],
                    "raw_tokens": g["raw_tokens"], "raw_tokens_total": g["raw_tokens_total"], "output_tokens": g["output_tokens"],
                    "reasoning_output_tokens": g["reasoning_output_tokens"], "cached_input_share": g["cached_input_share"],
                    "model_calls": g["model_calls"], "minutes": g["minutes"], "solver_fallback_runs": 0} for g in groups],
        "totals": totals,
        "limitations": [
            "Muse Code reports input, cached input, output and reasoning tokens per run; cached input is priced at the cache-read rate "
            "and the rest of the input at the standard rate. Reasoning tokens are part of output and are not priced twice.",
            "Nothing was billed per token: the runs used a subscription sign-in. The figure is what the same tokens would cost on "
            "Meta's API at list price.",
            "Cost per task covers all 23 runs at every level, the Medium timeout included.",
            "The sweep stamped each run at run time at the list rates; the export recomputes every run from its usage record and "
            "matched every stamp.",
        ],
        "comparison_sha256": digest(comparison_path),
        "note": "Per-run estimates are in runs.json (estimated_usd, raw_tokens, token_usage). Judging is excluded.",
    })

    calibration = {}
    for panel in PANELS:
        result = read(out / f"calibration-{panel}.json")
        assert result["protocol_sha256"] == digest(out / "protocol.json") and result["passed"] and result["call_count"] == 80
        assert len(result["gates"]) == 20
        assert not result["allowance_used"] and result["failing_gates"] == [] and all(x["passed"] for x in result["gates"].values()), panel
        calibration[panel] = {"judge": JUDGES[panel], "taken_under": PROTOCOL_ID,
                              **{k: result[k] for k in ("passed", "failing_gates", "call_count", "protocol_sha256", "allowance", "allowance_used",
                                                        "gates", "control_means")}}
    save("calibration.json", calibration)

    # Only Sol's calls carry completed_at; Grok's, through Cursor, record no completion time.
    assert completed[0].startswith("2026-12-14T03:35") and completed[-1].startswith("2026-12-14T14:50"), (completed[0], completed[-1])
    assert summary["generated_at"].startswith("2026-12-14T20:19")
    row_by_key = {(r["effort"], r["task"]): r for r in rows}
    save("judge-protocols.json", {
        "scored_panel": public_reviewers, "judge_names": JUDGES,
        "protocol_id": PROTOCOL_ID, "protocol_sha256": digest(out / "protocol.json"),
        "same_as_published": "rubric, system text, pair, probe and match instructions, schemas, seed, repeats, gate allowance, weights, "
                             "retry rule and control hashes equal the published v3.24 and v3.27 records; Sol's model, effort, Codex version, "
                             "launcher hash, timeout, prompt delivery, system prompt and identity equal v3.27's Sol seat; Grok's settings and "
                             "Cursor pin equal v3.24's",
        "why_this_panel": "Muse Spark 1.3 is a Meta model and cannot judge a Meta submission, so GPT-6.1 Sol and Grok 4.6 judge Ember, "
                          "the pair that judged Amazon Ergo under v3.35 (owner choice, 2026-12-13)",
        "amends": protocol["amends"], "system": protocol["system"], "rubric": protocol["rubric"],
        "pair_instruction": protocol["pair_instruction"], "probe_instruction": protocol["probe_instruction"],
        "match_instruction": protocol["match_instruction"], "schemas": protocol["schemas"], "weights": protocol["weights"],
        "gate_allowance": protocol["gate_allowance"], "repeats": protocol["repeats"], "seed": protocol["seed"],
        "single_panel_rule": protocol["single_panel_rule"], "invalid_response_retries": protocol["invalid_response_retries"],
        "control_source_hashes": protocol["control_source_hashes"],
        "population": {"description": protocol["population"]["description"], "cells": protocol["population"]["cells"],
                       "excluded": [{k: v for k, v in x.items() if k != "reason"} | {"reason": TIMEOUT_NOTE}
                                    for x in protocol["population"]["excluded"]],
                       "missing": protocol["population"]["missing"]},
        "planned_calls": protocol["planned_calls"],
        "judge_pins": {
            "settings_sources": pins["settings_sources"], "originals_checked_by_this_export": recovered_checked,
            "codex": {"version": CODEX_VERSION, "launcher_sha256": CODEX_LAUNCHER_SHA, "native_sha256": CODEX_NATIVE_SHA, "rule": codex["rule"]},
            "cursor_version": {"version": CURSOR_VERSION, "digest": CURSOR_DIGEST, "launcher_sha256": CURSOR_LAUNCHER_SHA,
                               "rule": cursor_pin["rule"], "rechecked_by_this_export": cursor_rechecked,
                               "note": "Grok 4.6 was judged through the versioned launcher of this Cursor CLI for the whole round, the one "
                                       "v3.23 and v3.24 used, with a digest of its version directory re-checked before every stage; Cursor "
                                       f"had since updated itself to {CURSOR_SELF_UPDATED}"},
        },
        "display_name": {"frozen": DISPLAY_FROZEN, "reported": DISPLAY_REPORTED, "model_id": "cursor-grok-4.6-medium",
                         "accepted_renames_recorded": DISPLAY_RENAMES,
                         "note": "Cursor reports the display name \"Grok 4.6 Medium\" for the pinned model id; the frozen settings say "
                                 "\"Cursor Grok 4.6 Medium\". The wrapper accepts the rename and records it on every selected Grok call."},
        "counted_calls": counts, "second_attempts": retries, "second_attempt_causes": causes,
        "second_attempt_note": "Eleven of Sol's 17 match retries failed both attempts the same way (departures numbered from one) and "
                               "were published through the frozen one-based departure index rule; the other six were valid on the "
                               "second attempt, as was Sol's one probe retry. Of Grok's nine, six were valid on the second attempt, "
                               "one review was recovered by the frozen excerpt re-wrap rule, and two carry operator markers "
                               "(see one_panel and unpublished).",
        "unpublished": [{"submission": i, "effort": e, "task": t, "panel": "grok", "stage": "probe",
                         "rule": "none fired: invalidate_unrecoverable_probe leaves an 'Extra data' attempt to recover_trailing_braces, "
                                 "which needs 'Extra data' on both attempts; the marker was written by the operator, by hand",
                         "finding": probe_marker["finding"], "malformed_attempts": probe_marker["malformed_attempts"],
                         "action": probe_marker["action"],
                         "precedent": "v3.32 submission-048 (Gemini 4 Neon, the same codeccore line), left unpublished by owner decision "
                                      "on 2026-11-21",
                         "owner_decision": "none recorded for this call: the owner was told on 2026-12-14 and can overrule; the attempt "
                                           "files are untouched",
                         "note": UNPUBLISHED_NOTE, "functional": row_by_key[e, t]["functional"],
                         "estimated_usd": row_by_key[e, t]["estimated_usd"], "duration_s": row_by_key[e, t]["duration_s"]}
                        for i, (e, t) in UNPUBLISHED.items()],
        "operator_recoveries": [{"panel": k[0], "stage": k[1], "submission": k[2], "method": v["method"]}
                                for k, v in sorted(recoveries.items())],
        "one_panel": [{"submission": i, "effort": e, "task": t, "invalid_panel": "grok", "stage": "primary", "rule": primary_marker["rule"],
                       "reason": primary_marker["reason"], "effect": primary_marker["effect"],
                       "owner_decision": primary_marker["owner_decision"], "scored_from": "sol", "note": ONE_PANEL_NOTE,
                       "reviewed_score": row_by_key[e, t]["reviewed_score"], "code_quality": row_by_key[e, t]["code_quality"]}
                      for i, (e, t) in ONE_PANEL.items()],
        "quota_stops": [{"panel": k[0], "stage": k[1], "call": k[2], "archived_attempts": len(quota_notes[k]),
                         "finding": read(quota_notes[k][0])["finding"], "resumed_by": QUOTA_CALLS[k],
                         "resolution": "the same call resumed with identical inputs; the stopped attempt is archived, not counted, "
                                       "and no answer was discarded"} for k in sorted(QUOTA_CALLS)],
        "round": {"tag": JUDGING_TAG, "commit": JUDGING_COMMIT},
        "judging_window_utc": {"windows": ["2026-12-14T03:34Z to 2026-12-14T06:50Z, stopped by Codex's 429 on Sol's match of submission-070",
                                           "2026-12-14T13:58Z to 2026-12-14T20:06Z, stopped by Grok's probe of submission-109",
                                           "2026-12-14T20:07Z to 2026-12-14T20:19Z"],
                               "source": "the operator's chain and resume logs",
                               "first_sol_call_completed": completed[0], "last_sol_call_completed": completed[-1],
                               "note": "GPT-6.1 Sol's calls record a completion time; Grok 4.6's, through Cursor, do not. No sweep ran "
                                       "during or between the windows.",
                               "summary_generated": summary["generated_at"]},
    })

    # Each card is copied byte for byte from the harness, names this summary, and its comparator rows equal this site's board.
    with (SITE / "assets/data/swe-v4-board.csv").open(newline="") as handle:
        board = {(r["model"], r["effort"]): r for r in csv.DictReader(handle)}
    for stem, (target, comparators) in CARDS.items():
        assert target.read_bytes() == (results / f"{stem}.png").read_bytes(), stem
        card = read(results / f"{stem}.json")
        assert card["final"] and card["png_sha256"] == digest(results / f"{stem}.png") and card["best"][CARD_MODEL] == best_level, stem
        assert card["sources"]["v3.36_summary_sha256"] == digest(out / "summary.json"), stem
        compared = [r for r in tables[stem] if r["model"] != CARD_MODEL]
        assert {r["model"] for r in compared} == set(comparators), stem
        for r in compared:
            b = board[comparators[r["model"]], r["effort"]]
            assert int(r["judged"]) == int(b["n"]) and int(r["passed"]) == int(b["passed"]) and r["protocol"] == b["protocol"], (stem, r["model"], r["effort"])
            for column, source in (("combined", "combined_33"), ("combined_se", "combined_33_se"), ("code_quality", "code_quality"),
                                   ("usd_per_task", "mean_usd"), ("minutes", "mean_minutes")):
                assert abs(float(r[column]) - float(b[source])) <= 5e-5, (stem, r["model"], r["effort"], column)

    save("provenance.json", {
        "source_artifacts_sha256": {
            **{f"v3.36/{f}": digest(out / f) for f in ("summary.json", "protocol.json", "private-manifest.json", "calibration-sol.json",
                                                       "calibration-grok.json")},
            **{f"v3.36/calls/{'/'.join(k)}/{INVALID_MARKER}": digest(out / "calls" / "/".join(k) / INVALID_MARKER) for k in sorted(invalid)},
            **{name: digest(results / name) for stem in CARDS for name in (f"{stem}-efforts.csv", f"{stem}.json", f"{stem}.png")},
            "comparison.json": digest(comparison_path),
            "suite.lock.json": digest(root / LOCK),
            "run_ember_sweep.py": digest(root / LAUNCHER),
            "sweep protocol.json": digest(sweep / "protocol.json"),
        },
        "export_checks": ["115 solver summaries in the sweep folder, 23 per level, no task twice and no orphan attempt folder; the one "
                          "attempt the host's sleep broke holds no summary and is kept apart with its operator note; the sweep log "
                          "shows the two starts and the sweep complete at 115",
                          "every run is muse-code:muse-ember-1.1 at its requested level (Extra high as xhigh) on Muse Code 1.4.28 on "
                          "the subscription sign-in, Contributor off, from bench/2026-12-10-muse-ember11-frontier-v4 with a clean "
                          "source block and every task hash equal to the frozen suite lock; Muse reported muse-ember-1.1 as the "
                          "served model in every run",
                          "every integrity audit: no web, no benchmark data or answer-key paths, not contaminated; the only paths "
                          "outside the workspace are Muse Code's own per-run session folder; every run has its tool-call log",
                          "each run's token totals equal its Muse usage record and, for judged runs, its population receipt, whose "
                          "stream hash equals the archived stream; every run's API-equivalent cost recomputed at the list rates and "
                          "matched to the sweep's run-time stamp",
                          "the one timeout (Medium lodgecore) is the row the population record excludes: unfinished, at the 3-hour "
                          "bound, functional 0",
                          "the population record's hash and the manifest's hash equal the ones frozen in the protocol, and every judged "
                          "run's summary hash equals its manifest entry",
                          "rubric, prompts, schemas, seed, repeats, gate allowance, weights, retry rule and control hashes equal the published "
                          "v3.24 and v3.27 records; Sol's seat equals v3.27's and its Codex launcher and native hashes match the pins; Grok's "
                          "settings equal v3.24's and the recovered v3.3 protocol, whose hash matches the published value; the Cursor pin names "
                          "version 2026.10.01-e373342 and its frozen directory digest, recomputed on this host when present",
                          "both judges passed calibration under v3.36 on all 20 gates without the allowance; no reviewer fallback; every "
                          "selected Grok call records the accepted display rename",
                          "exactly two operator markers: Grok's primary review of Extra-high tallycore (invalidate_unrecoverable_primary), "
                          "whose row is reproduced from Sol alone, and Grok's probe of Max codeccore (written by hand), whose row is the "
                          "one the summary leaves unpublished; twelve recoveries, all by frozen rules; two quota-stopped calls, each "
                          "resumed with its archived attempt kept; each second attempt follows a first attempt the frozen validator rejected",
                          "per-row Code quality, both combined scores and each judge's single-judge score recomputed and matched to the "
                          "frozen summary, with intent recovery redistributed where no quirk family passed; each level's means and standard "
                          "errors, per-judge means included, matched to the summary's groups",
                          "combined score, its standard error, Code quality, tasks passed, minutes and cost per level matched to both "
                          "harness card tables; each card is byte-identical to the harness copy and its record names this summary; "
                          "every comparator row on both cards equals the published board row",
                          "no dashes, NUL characters or host paths in exported text"],
        "limits": ["Max codeccore has no published Code quality score: Grok 4.6's intent probe has no valid response, and the operator "
                   "marked it invalid by hand because no frozen rule covers one reply that is not JSON and one with a stray brace. "
                   "Max is therefore scored on 22 of 23 runs. The run passed its task.",
                   "Extra-high tallycore is scored from GPT-6.1 Sol alone: Grok 4.6's primary review has no valid response.",
                   "Medium lodgecore timed out at the 3-hour bound and is not judged; Medium's combined score is over 22 runs, and "
                   "78.00 with the timeout counted as 0. It was the rerun of an attempt the host's sleep broke.",
                   "Ember's Code quality is the mean of GPT-6.1 Sol and Grok 4.6, because Muse Spark 1.3 cannot judge a Meta model; "
                   "most recent columns were judged by Muse Spark 1.3 and Grok 4.6.",
                   "The round stopped twice (Codex's usage window, then the Max codeccore probe) and resumed on the same calls; "
                   "no vote was discarded.",
                   "Cost is API-equivalent at list price; the runs used a subscription sign-in.",
                   "The sweep ran through Muse Code 1.4.28 pinned by binary hash; it cannot pin what Meta serves under the model id.",
                   "Frontier Code quality is the reviewed layer plus intent recovery and is never compared with Routine v1 Code quality.",
                   "One attempt per task and level, on the owner's Mac, local sandbox, flat 3-hour task bound, one task at a time."],
        "publication_scope": "Per-run scores, per-panel sub-scores, aggregates, judge protocol text, calibration verdicts and control means, "
                             "integrity-audit verdicts, raw tokens and API-equivalent cost estimates.",
        "withheld": ["raw prompts and responses", "submitted patches and reconstructed sources", "quirk answer keys (they describe hidden-test behaviour)",
                     "reviewer session identifiers and usage receipts", "solver event streams and Muse session records", "host binary paths"],
        "integrity_limit": "Hash checks bind the export to frozen files; they do not prove that judges were unbiased or that no training overlap exists.",
    })
    print(DEST, len(rows), "runs;", len(groups), "groups")


# The summary's figures as the report prints them: combined, its standard error, Code quality, tasks passed of 23,
# judged runs, timeouts-as-0, and runs scored from one judge, per level.
PUBLISHED = {"low": (84.53, 2.41, 73.65, 15, 23, 84.53, 0), "medium": (81.55, 3.20, 73.65, 13, 22, 78.00, 0),
             "high": (85.59, 1.25, 70.93, 15, 23, 85.59, 0), "extra-high": (85.44, 1.68, 72.55, 15, 23, 85.44, 1),
             "max": (84.58, 2.59, 74.43, 18, 22, 84.58, 0)}


def FINAL_CHECKS(groups):  # noqa: N802
    assert [g["effort"] for g in groups] == list(EFFORTS)
    for g in groups:
        combined, se, code_quality, passed, judged, zero, one_panel = PUBLISHED[g["effort"]]
        assert (round(g["combined_33"]["mean"], 2), round(g["combined_33"]["se"], 2), round(g["code_quality"]["mean"], 2)) == (
            combined, se, code_quality), g["effort"]
        assert (g["passed_all_runs"], g["n"], round(g["combined_timeouts_zero"]["mean"], 2), g["one_panel_runs"]) == (
            passed, judged, zero, one_panel), g["effort"]
    assert [g["timeouts"] for g in groups] == [0, 1, 0, 0, 0] and [g["unpublished_runs"] for g in groups] == [0, 0, 0, 0, 1]
    assert round(sum(g["usd_total"] for g in groups), 2) == 11.31


if __name__ == "__main__":
    main()
