"""Export the public record of Amazon Ergo 1.0 on Frontier v4 through Kiro CLI, judged under v3.35.

Adapted from the v3.33 GPT-6.2 Astra export, with the parts the Ergo column
forces: one column at Kiro's default, Kiro credits in place of tokens and
cost, four runs not judged, and the panel of GPT-6.1 Sol and Grok 4.6. Same
publication scope: per-run scores, per-panel sub-scores, aggregates, judge
protocol text, calibration verdicts and Kiro credits. Raw prompts, patches,
quirk answer keys and host paths are withheld. Run from the site root:

    python3 scripts/export_swe_v4_v335_evidence.py --harness-root ../VulcanBench \\
        --judging ../VulcanBench-runs/<v3.35 run worktree>/runs-code-quality-maintenance-v3.35

--harness-root holds the sweep (runs-effort-amazon-ergo-kiro/default and the
discarded first hedgecore attempt), the population record and card in
docs/results/swe-v4-amazon-ergo-2026-12, the suite lock, the sweep launcher and
its log. --judging is the v3.35 round directory, which lives in its run worktree.

What differs from the GPT-6.2 Astra export, all forced by the sweep or its judging:

- One column, "default": Kiro withdrew Ergo's effort levels on 2026-12-02, so
  the owner chose one column at Kiro's default (no --effort; every run's Kiro
  session records no effort level, which this export re-reads).
- No tokens and no price: Kiro reports plan credits only. Each row carries its
  Kiro credits and model requests; cost and tokens are unavailable, not zero.
- Four runs are not judged under the existing rules: depotcore, granarycore and
  paddockcore stopped at Kiro's 300-request turn cap (graded for function like
  timeouts, unfinished), and cellarcore changed no source file. They count in
  Passed over all 23 runs, and combined_unjudged_zero counts them as 0.
- Hedgecore ran twice: its first attempt ended on Kiro's max_tokens stop, which
  the adapter does not grade, and the owner allowed the rerun. The first attempt
  is listed with its credits and is not scored.
- Judges: GPT-6.1 Sol (medium, Codex CLI 0.159.0, the v3.27 seat) and Grok 4.6
  (Cursor 2026.10.01-e373342), after Meta's billing error stopped v3.34 before
  its first counted call.
- One operator recovery: Sol's match of submission-005 numbered departures from
  one on both attempts and was published through the frozen one-based index rule.
"""

import argparse
import csv
import hashlib
import json
import statistics
from collections import Counter
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
DEST = SITE / "assets/data/swe-v4-amazon-ergo-v335"
SCORES = SITE / "assets/data/swe-v4-amazon-ergo-v335-scores.csv"
CARD_STEM = "ergo-vs-frontier"
CARDS = {f"{CARD_STEM}.png": SITE / "assets/cards/swe-v4-amazon-ergo-v335.png"}
# Card key to published board model name and the level the card shows (each lab's best published column).
COMPARATORS = {"Claude Fable 5.2": ("Fable 5.2", "max"), "Grok 4.7": ("Grok 4.7", "extra-high"),
               "GPT-6.2 Astra": ("GPT-6.2 Astra", "max"), "Gemini 4 Neon": ("Gemini 4 Neon", "high")}
EFFORT = "default"
EFFORTS = (EFFORT,)
MODEL = "ergo"
NAMES = {MODEL: "Amazon Ergo 1.0"}
SOLVER = "kiro:amazon-ergo"
API_MODEL = "amazon-ergo"
PANELS = ("sol", "grok")
JUDGES = {"sol": "GPT-6.1 Sol", "grok": "Grok 4.6"}
WEIGHTS = {"functional": 0.50, "quality": 0.085, "security": 0.085, "code_quality": 0.33}
SPLIT_WITHOUT_L3 = {"l1": 0.24, "l2": 0.09}
PROTOCOL_ID = "code-quality-maintenance-v3.35"
RESULTS = "docs/results/swe-v4-amazon-ergo-2026-12"
LOCK = "tasks/coding-intelligence-index-v4/suite.lock.json"
SWEEP = "runs-effort-amazon-ergo-kiro/default"
DISCARDED = "runs-effort-amazon-ergo-kiro/discarded-unscored/default-max-tokens"
LAUNCHER = "logs/ergo-kiro.launch.sh"
SWEEP_LOG = "logs/ergo-kiro.log"
TAG, COMMIT = "bench/2026-12-03-amazon-ergo-frontier-v4-default", "f4e7ba513c2c5f1789420bef017dcda22108f250"
JUDGING_TAG, JUDGING_COMMIT = "bench/2026-12-06-amazon-ergo-judging-v335", "1e45e5fae5e63a51088b9f54b5f630189bb695b3"
CLI_VERSION = "3.8.1"
CLI_LABEL = "Kiro CLI 3.8.1"
PLAN = "Kiro Pro+"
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
CURSOR_SELF_UPDATED = "2026.11.22-e9042b2"
DISPLAY_FROZEN, DISPLAY_REPORTED = "Cursor Grok 4.6 Medium", "Grok 4.6 Medium"
DISPLAY_RENAMES = 142  # every selected Grok call records the accepted rename
RETRIES = {"sol": 1, "grok": 1}
RETRY_CAUSES = {"sol": {"Matched quirk must cite a listed departure": 1}, "grok": {"JSON syntax error": 1}}
RECOVERY = ("sol", "match", "submission-005")
# The four runs the population excludes, by task, and why.
NOT_JUDGED = {"legacy-depotcore-binary-parity": "request_cap", "legacy-granarycore-binary-parity": "request_cap",
              "legacy-paddockcore-binary-parity": "request_cap", "legacy-cellarcore-binary-parity": "no_source_change"}
NOT_JUDGED_NOTE = {
    "request_cap": "not judged: Kiro stopped the turn at its 300-request cap before the model finished; graded for function like a "
                   "timeout, with no finished code to review",
    "no_source_change": "not judged: the run changed no source file (Ergo wrote a file-write tool call as plain reply text and Kiro "
                        "ended the turn), so there is no code to review; counts as a failed task",
}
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


def kiro_usage(run_dir):
    """The run's one kiro_usage trace event: credits, their split and model requests."""
    (event,) = [e for e in map(json.loads, (run_dir / "trace.jsonl").read_text().splitlines()) if e.get("type") == "kiro_usage"]
    return event["data"]


def stop_reason(run_dir):
    (finished,) = [e for e in map(json.loads, (run_dir / "cli-agent-stream.jsonl").read_text().splitlines()) if e.get("type") == "runFinished"]
    return finished["data"]["stopReason"]


def solver_facts(run_dir, task, lock):
    """Checks every run must pass, and the facts each row carries from the solver side."""
    solver = read(run_dir / "summary.json")
    assert solver["model"] == SOLVER and solver["task_id"] == task and "effort" not in solver, run_dir.name
    agent = solver["cli_agent"]
    assert (agent["harness"], agent["harness_version"], agent["billing"], agent["plan_name"]) == ("kiro", CLI_VERSION, "subscription", PLAN)
    assert agent["requested_model"] == agent["reported_model"] == API_MODEL and agent["model_identity_confidence"] == "harness-recorded"
    assert agent["reported_effort"] is None and agent["served_model_switches"] == 0, run_dir.name
    # The default column: no effort level reached Kiro's session record.
    (session,) = list((run_dir / "kiro-session").rglob("session.json"))
    record = read(session)
    assert "effortLevel" not in record and record["modelId"] == API_MODEL, run_dir.name
    source = solver["source"]
    assert source["harness"]["describe"] == TAG and source["harness"]["commit"] == COMMIT, run_dir.name
    assert not source["harness"]["dirty"] and not source["dirty"] and not source["allow_dirty"], run_dir.name
    assert solver["task_hash"] == lock[task], run_dir.name
    audit = solver["integrity_audit"]
    assert audit["web"]["verdict"] == "no_web" and not audit["contaminated"] and not audit["web"].get("contaminated"), run_dir.name
    assert audit["filesystem"]["benchmark_data_paths"] == [] and audit["filesystem"]["answer_key_paths"] == [], run_dir.name
    assert solver["duration_s"] < 10800 and not solver["scores"].get("budget_exceeded"), run_dir.name
    # Kiro reports credits, not tokens: no token count and no cost anywhere in the summary.
    assert solver["total_tokens"] == 0 and all(v == 0 for v in solver["tokens"].values()) and solver["cost_usd"] is None, run_dir.name
    assert solver["economics"]["api_equivalent_cost_usd"] is None and agent["cli_reported_cost_usd"] is None, run_dir.name
    usage = kiro_usage(run_dir)
    assert abs(usage["credits"] - agent["cli_reported_credits"]) < 1e-6, run_dir.name
    subtype, reason = agent["subtype"], stop_reason(run_dir)
    assert (subtype, reason, solver["finished"]) in (("completed", "end_turn", True), ("max_turns", "max_turn_requests", False)), run_dir.name
    hidden = solver["verifier"]["fail_to_pass"]
    return solver, {
        "solver_cli_version": CLI_LABEL, "source_tag": TAG, "task_hash": solver["task_hash"],
        "requested_model": API_MODEL, "requested_effort": None, "kiro_effort_recorded": None, "model_identity": "harness-recorded",
        "integrity_audit": {"web": "no_web", "benchmark_data_paths": 0, "answer_key_paths": 0, "contaminated": False},
        "hidden_behaviours_fixed": sum(1 for v in hidden.values() if v), "hidden_behaviours": len(hidden),
        "kiro_stop_reason": reason, "solver_subtype": subtype,
        "kiro_credits": agent["cli_reported_credits"], "model_requests": usage["model_requests"],
        "raw_tokens": None, "token_usage": None, "estimated_usd": None,
    }


def call_records(out):
    """Operator markers, recoveries, counted calls and second attempts under calls/."""
    def key(p):
        return (p.parents[1].parent.name, p.parents[1].name, p.parent.name)
    invalid = {key(p): read(p) for p in (out / "calls").glob("*/*/*/operator-invalid*.json")}
    recoveries = {}
    for p in (out / "calls").glob("*/*/*/selected.json"):
        selected = read(p)
        if "operator_recovery" in selected:
            recoveries[key(p)] = selected["operator_recovery"]
    counts = {p: {s: sum(1 for d in (out / "calls" / p / s).iterdir() if d.is_dir()) if (out / "calls" / p / s).is_dir() else 0
                  for s in ("calibration", "primary", "repeat", "pairwise", "probe", "match")} for p in PANELS}
    retried = {p: [d for d in (out / "calls" / p).glob("*/*") if len(list(d.glob("attempt-*.json"))) > 1] for p in PANELS}
    causes = {}
    for p, dirs in retried.items():
        found = Counter()
        for d in dirs:
            attempts = sorted(d.glob("attempt-*.json"))
            first, last = read(attempts[0]), read(attempts[-1])
            accepted = last.get("status") == "complete" or last.get("error") == f"Judge model changed: {DISPLAY_REPORTED}"
            recovered = (p, d.parent.name, d.name) == RECOVERY and last["error"] == first["error"]
            assert len(attempts) == 2 and first["status"] == "failed" and (accepted or recovered) and (d / "selected.json").is_file(), d.name
            error = first["error"]
            found["JSON syntax error" if error.startswith("Expecting ") else error] += 1
        causes[p] = dict(found)
    retries = {p: len(v) for p, v in retried.items()}
    completed = sorted(t for t in (read(p).get("completed_at") for p in (out / "calls").glob("*/*/*/attempt-*.json")) if t)
    return invalid, recoveries, counts, retries, causes, completed


def main():  # noqa: PLR0912, PLR0915, one linear export
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--harness-root", type=Path, default=SITE.parent / "VulcanBench")
    parser.add_argument("--judging", type=Path, required=True, help="the runs-code-quality-maintenance-v3.35 directory")
    args = parser.parse_args()
    root = args.harness_root.resolve()
    out = args.judging.resolve()
    lock = read(root / LOCK)["tasks"]
    results = root / RESULTS
    summary, protocol = read(out / "summary.json"), read(out / "protocol.json")
    manifest = {r["id"]: r for r in read(out / "private-manifest.json")}
    comparison_path = results / "comparison.json"
    comparison = read(comparison_path)

    # The round: one protocol, both judges passing, all 19 judged submissions published, every binding hash intact.
    assert summary["protocol"] == protocol["id"] == PROTOCOL_ID
    assert summary["passing_panels"] == list(PANELS) and summary["failed_panels"] == []
    assert summary["expected_submissions"] == summary["published_submissions"] == len(manifest) == len(summary["rows"]) == 19
    assert summary["ready_for_publication"] and summary["fallback_reviews"] == {p: 0 for p in PANELS} and summary["self_preference"] == {}
    assert not summary["human_calibrated"] and not summary["humans_involved"]
    assert protocol["source_comparison_sha256"] == digest(comparison_path)
    assert protocol["manifest_sha256"] == digest(out / "private-manifest.json")
    assert protocol["scored_siblings"] == {} and protocol["sensitivity_panels"] == {}
    assert comparison["cells"] == protocol["population"]["cells"] == {f"{MODEL}/{EFFORT}": 19}
    assert comparison["missing"] == protocol["population"]["missing"] == []
    assert comparison["excluded"] == protocol["population"]["excluded"]
    assert {x["task"]: x["solver_subtype"] for x in comparison["excluded"]} == {
        t: ("max_turns" if why == "request_cap" else "completed") for t, why in NOT_JUDGED.items()}
    assert all(x["reason"].startswith("Incomplete source run: ") and x["effort"] == EFFORT for x in comparison["excluded"])
    assert comparison["levels"] == {MODEL: list(EFFORTS)} and len(comparison["rows"]) == 19
    record_by_run = {r["run_id"]: r for r in comparison["rows"]}

    # The judges: Sol in the v3.27 seat as published, Grok 4.6 on the v3.24 settings and Cursor pin as published.
    assert set(protocol["reviewers"]) == set(PANELS)
    sol, grok = protocol["reviewers"]["sol"], protocol["reviewers"]["grok"]
    assert (sol["model"], sol["effort"], sol["codex_version"], sol["lab"]) == ("gpt-6.1-sol", "medium", CODEX_VERSION, "OpenAI")
    assert sol["neutrality"] == "neutral for Amazon submissions"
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

    # Operator records: no invalidation and no quota stop; one recovery, Sol's match of submission-005, by the frozen rule.
    invalid, recoveries, counts, retries, causes, completed = call_records(out)
    assert invalid == {} and list(recoveries) == [RECOVERY], (invalid, recoveries)
    recovery = recoveries[RECOVERY]
    assert recovery["method"] == "one-based departure indexes moved to zero-based; statuses untouched"
    assert [d for d in (out / "calls").glob("*/*/*/quota-stops")] == []
    grok_calls = [read(q) for q in (out / "calls/grok").glob("*/*/selected.json")]
    assert {c["model_reported"] for c in grok_calls} == {DISPLAY_REPORTED} and grok["display_name"] == DISPLAY_FROZEN
    assert sum("label renamed by the provider" in json.dumps(c.get("operator_review")) for c in grok_calls) == DISPLAY_RENAMES == len(grok_calls)
    assert counts == {p: {"calibration": 80, "primary": 19, "repeat": 5, "pairwise": 0, "probe": 19, "match": 19} for p in PANELS}, counts
    assert retries == RETRIES and causes == RETRY_CAUSES, (retries, causes)
    assert not (out / "reconstruction").exists()

    # Every solver summary in the column folder: 23 runs, no task twice, no orphan attempt folder; plus the discarded first
    # hedgecore attempt, which holds no summary and ended on Kiro's max_tokens stop.
    sweep = root / SWEEP
    found = {}
    for p in sorted(sweep.glob("legacy-*/summary.json")):
        task = read(p)["task_id"]
        assert task not in found, task
        found[task] = p.parent
    assert len(found) == 23 and set(found) == set(lock)
    assert not [p for p in sweep.glob("legacy-*") if p.is_dir() and not (p / "summary.json").exists()]
    assert {d.name for d in found.values()} == set(record_by_run) | {x["run_id"] for x in comparison["excluded"]}
    (discarded,) = list((root / DISCARDED).glob("legacy-*"))
    assert discarded.name.startswith("legacy-hedgecore-binary-parity-") and not (discarded / "summary.json").exists()
    assert stop_reason(discarded) == "max_tokens"
    discarded_usage = kiro_usage(discarded)
    launcher, log = (root / LAUNCHER).read_text(), (root / SWEEP_LOG).read_text()
    assert "kiro-cli-3.8.1" in launcher and "MODEL=kiro:amazon-ergo" in launcher and 'default) kiro_level=""; effort_args=()' in launcher
    assert f"tagged {TAG} at {COMMIT[:9]}" in log and f"=== ERGO START 2026-12-03 09:11:09 at {TAG}" in log
    assert "effort=default (kiro default) attempt 1, 0/23 done" in log and "effort=default (kiro default) attempt 2, 22/23 done" in log
    assert "effort=default (kiro default) attempt 3" not in log and log.count("effort=default COMPLETE (23/23)") == 1
    DEST.mkdir(parents=True, exist_ok=True)

    rows = []
    for entry in summary["rows"]:
        run = manifest[entry["id"]]
        task = run["task"]
        assert run["model"] == entry["model"] == MODEL and run["effort"] == entry["effort"] == EFFORT and task == entry["task"]
        assert not run.get("fallback") and not entry["fallback"] and run["solver_cli_version"] == CLI_VERSION
        run_dir = found[task]
        assert run_dir.name == run["run_id"] and digest(run_dir / "summary.json") == run["source_hashes"]["summary"], run["run_id"]
        solver, facts = solver_facts(run_dir, task, lock)
        assert solver["finished"] and facts["solver_subtype"] == "completed" == run["solver_subtype"]
        receipt = run["solver_receipt"]
        assert receipt["kiro_credits"] == run["kiro_credits"] == facts["kiro_credits"] and receipt["model_requests"] == facts["model_requests"]
        assert receipt["raw_tokens"] is None and receipt["usage"] is None and run["api_equivalent_cost_usd"] is None
        assert receipt["stream_sha256"] == digest(run_dir / "cli-agent-stream.jsonl") and receipt["result_receipts"] == 1
        assert run["duration_s"] == solver["duration_s"]
        assert (run["functional"], run["quality"], run["security"]) == (solver["scores"]["functional"], solver["scores"]["quality"],
                                                                         solver["scores"]["security"])
        record = record_by_run[run["run_id"]]
        assert {k: v for k, v in record.items() if k != "source_directory"} == {k: v for k, v in run.items() if k in record and k != "source_directory"}
        panels = entry["panels"]
        assert not any(panels[p]["reviewer_fallback"] for p in PANELS)
        valid = [p for p in PANELS if panels[p]["l1"] is not None]
        assert valid == list(PANELS), entry["id"]
        published = entry["published"]
        l1 = statistics.mean(panels[p]["l1"]["score"] for p in valid)
        assert all((panels[p]["l2"] is None) == (panels[p]["l2_denominator"] == 0) for p in PANELS), entry["id"]
        intents = [panels[p]["l2"] for p in valid if panels[p]["l2"] is not None]
        assert len(intents) in (0, len(valid)), entry["id"]
        l2 = statistics.mean(intents) if intents else None
        assert published["l2_redistributed"] == (l2 is None) == (len(run["passed_families"]) == 0), entry["id"]
        assert abs(l1 - published["l1"]) < 1e-9 and (l2 is None and published["l2"] is None or abs(l2 - published["l2"]) < 1e-9)
        code_quality = code_quality_of(l1, l2)
        assert abs(code_quality - published["code_quality"]) < 1e-9, run["run_id"]
        combined_33 = composite(run, code_quality, WEIGHTS["code_quality"])
        combined_20 = composite(run, code_quality, 0.20)
        assert abs(combined_33 - published["composite_v3"]) < 1e-9 and abs(combined_20 - published["composite_v2_profile"]) < 1e-9
        single = {p: composite(run, code_quality_of(panels[p]["l1"]["score"], panels[p]["l2"]), WEIGHTS["code_quality"]) for p in PANELS}
        rows.append({
            "model": MODEL, "effort": EFFORT, "task": task, "run_id": run["run_id"], "finished": True,
            "judged_under": PROTOCOL_ID, "judged": "published", "status": "judged", "scored_panels": valid,
            "functional": run["functional"], "automated_quality": run["quality"], "security": run["security"],
            "reviewed_score": l1, "intent_recovery": l2, "intent_recovery_redistributed": l2 is None, "code_quality": code_quality,
            "combined_33": combined_33, "combined_unjudged_zero": combined_33, "combined_20_profile": combined_20,
            "combined_single_judge": single,
            "panels": {p: {"readability": panels[p]["l1"]["readability"], "maintainability": panels[p]["l1"]["maintainability"],
                           "reviewed_score": panels[p]["l1"]["score"], "intent_recovery": panels[p]["l2"],
                           "scored_quirks": panels[p]["l2_denominator"], "reviewer_fallback": False} for p in PANELS},
            "operator_recovery": (recovery["method"] if (("sol", "match", entry["id"]) == RECOVERY) else None),
            "passed_quirk_families": len(run["passed_families"]),
            "duration_s": run["duration_s"], "started_at": run["started_at"], "finished_at": run["finished_at"],
            "evidence_sha256": run["evidence_sha256"], **facts,
        })
    for ex in comparison["excluded"]:  # the four runs not judged: counted, timed and credited
        run_dir = found[ex["task"]]
        assert run_dir.name == ex["run_id"]
        solver, facts = solver_facts(run_dir, ex["task"], lock)
        why = NOT_JUDGED[ex["task"]]
        assert solver["finished"] == ex["finished"] == (why == "no_source_change")
        assert solver["scores"]["functional"] == ex["functional"] and abs(solver["duration_s"] - ex["duration_s"]) < 1e-6
        if why == "no_source_change":
            assert solver["scores"]["functional"] == 0.0 and solver["scores"]["quality"] is None and solver["scores"]["security"] is None
            assert solver["scores"]["metric_details"]["quality"]["reason"] == "no recognized source files changed"
        else:
            assert facts["solver_subtype"] == "max_turns" and facts["kiro_stop_reason"] == "max_turn_requests"
        rows.append({
            "model": MODEL, "effort": EFFORT, "task": ex["task"], "run_id": ex["run_id"], "finished": solver["finished"],
            "judged_under": None, "judged": NOT_JUDGED_NOTE[why], "status": why, "scored_panels": [],
            "functional": solver["scores"]["functional"], "automated_quality": solver["scores"]["quality"],
            "security": solver["scores"]["security"], "reviewed_score": None, "intent_recovery": None,
            "intent_recovery_redistributed": None, "code_quality": None, "combined_33": None, "combined_unjudged_zero": 0.0,
            "combined_20_profile": None, "combined_single_judge": None, "panels": None, "operator_recovery": None,
            "passed_quirk_families": None, "duration_s": solver["duration_s"], "started_at": solver["started_at"],
            "finished_at": solver["finished_at"], "evidence_sha256": None, **facts,
        })
    rows.sort(key=lambda r: r["task"])
    assert len(rows) == 23 and {r["task"] for r in rows} == set(found)
    assert sum(r["judged"] == "published" for r in rows) == 19
    redistributed = sum(bool(r["intent_recovery_redistributed"]) for r in rows)
    hedgecore = next(r for r in rows if r["task"] == "legacy-hedgecore-binary-parity")
    assert hedgecore["functional"] == 1 and hedgecore["judged"] == "published"
    discarded_record = {"task": "legacy-hedgecore-binary-parity", "run_id": discarded.name, "kiro_stop_reason": "max_tokens",
                        "kiro_credits": discarded_usage["credits"], "model_requests": discarded_usage["model_requests"],
                        "scored": False,
                        "note": "Kiro stopped the turn on one reply's output limit, a stop the adapter does not grade; the launcher's "
                                "second attempt reran the task (owner choice, 2026-12-03) and the rerun is the scored hedgecore row"}

    save("runs.json", {
        "runs": len(rows), "published": 19, "not_judged": {k: sum(r["status"] == k for r in rows) for k in ("request_cap", "no_source_change")},
        "timeouts": 0, "weights": WEIGHTS, "code_quality_split": SPLIT_WITHOUT_L3, "judges": JUDGES,
        "judged_rule": "Code quality is the equal mean of both judges, each of whom has a valid review and a valid intent probe for every "
                       "judged submission; scored_panels lists them. Four runs are not judged (status request_cap or no_source_change).",
        "unjudged_rule": "combined_unjudged_zero counts each run that is not judged as a combined score of 0, as the board does for "
                         "timeouts; for a judged run it equals combined_33",
        "single_judge_rule": "combined_single_judge recomputes the combined score with Code quality from one judge's reviewed score and "
                             "intent recovery alone; it is a sensitivity figure, not the published score",
        "intent_recovery_rule": "When a submission passed no quirk family, intent recovery has no denominator and its 9 points move to the "
                                f"reviewed score for that submission (intent_recovery_redistributed); {redistributed} Ergo runs needed it",
        "hidden_behaviour_fields": "hidden_behaviours counts the task's fail-to-pass hidden tests; hidden_behaviours_fixed counts those the run passed",
        "credit_fields": {"kiro_credits": "the plan credits Kiro metered for the run's session, from the run's Kiro usage record",
                          "model_requests": "model requests Kiro made in the session"},
        "cost_fields": {"estimated_usd": "unavailable: Kiro reports plan credits, not tokens, and Amazon publishes no per-token Kiro price"},
        "token_fields": {"raw_tokens": "unavailable: Kiro reports no token counts"},
        "effort_rule": "one column at Kiro's default: no --effort was passed and every run's Kiro session records no effort level",
        "model_identity": "harness-recorded: Kiro records the model id it served (amazon-ergo) in each session",
        "discarded_attempts": [discarded_record],
        "rows": rows})

    def fmt(value, digits=4):
        return "" if value is None else f"{value:.{digits}f}"

    with (DEST / "runs.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["model", "effort", "task", "run_id", "status", "judged_under", "combined_33", "combined_unjudged_zero",
                         "combined_20_profile", "combined_sol_only", "combined_grok_only", "functional_pct", "automated_quality_pct",
                         "security_pct", "hidden_behaviours_fixed", "hidden_behaviours", "code_quality", "reviewed_score", "intent_recovery",
                         "intent_recovery_redistributed", "sol_reviewed", "sol_readability", "sol_maintainability", "sol_intent_recovery",
                         "grok_reviewed", "grok_readability", "grok_maintainability", "grok_intent_recovery", "passed_quirk_families",
                         "scored_panels", "finished", "kiro_stop_reason", "duration_s", "kiro_credits", "model_requests", "started_at",
                         "finished_at", "solver_cli_version", "task_hash", "evidence_sha256"])
        for r in rows:
            single = r["combined_single_judge"] or {}
            panel = r["panels"] or {}
            writer.writerow([NAMES[MODEL], r["effort"], r["task"], r["run_id"], r["status"], r["judged_under"] or "", fmt(r["combined_33"]),
                             fmt(r["combined_unjudged_zero"]), fmt(r["combined_20_profile"]), fmt(single.get("sol")), fmt(single.get("grok")),
                             f'{100 * r["functional"]:.2f}', fmt(None if r["automated_quality"] is None else 100 * r["automated_quality"], 2),
                             fmt(None if r["security"] is None else 100 * r["security"], 2), r["hidden_behaviours_fixed"], r["hidden_behaviours"],
                             fmt(r["code_quality"]), fmt(r["reviewed_score"]), fmt(r["intent_recovery"]),
                             "" if r["intent_recovery_redistributed"] is None else r["intent_recovery_redistributed"],
                             *[fmt(panel[p][k]) if panel else "" for p in PANELS
                               for k in ("reviewed_score", "readability", "maintainability", "intent_recovery")],
                             "" if r["passed_quirk_families"] is None else r["passed_quirk_families"], "+".join(r["scored_panels"]),
                             r["finished"], r["kiro_stop_reason"], r["duration_s"], fmt(r["kiro_credits"], 6), r["model_requests"],
                             r["started_at"], r["finished_at"], r["solver_cli_version"], r["task_hash"], r["evidence_sha256"] or ""])

    with (results / f"{CARD_STEM}.csv").open(newline="") as source:
        table = {r["model"]: r for r in csv.DictReader(source)}

    def panel_mean(r, key):
        return statistics.mean(r["panels"][p][key] for p in r["scored_panels"])

    judged = [r for r in rows if r["judged"] == "published"]
    g = {
        "model": MODEL, "effort": EFFORT, "n": len(judged), "runs": len(rows), "timeouts": 0, "unpublished_runs": 0,
        "not_judged": {k: sum(r["status"] == k for r in rows) for k in ("request_cap", "no_source_change")},
        "not_judged_tasks": sorted(r["task"] for r in rows if r["judged"] != "published"),
        "combined_33": mean_se(r["combined_33"] for r in judged), "combined_unjudged_zero": mean_se(r["combined_unjudged_zero"] for r in rows),
        "combined_20_profile": mean_se(r["combined_20_profile"] for r in judged),
        "combined_single_judge": {p: mean_se(r["combined_single_judge"][p] for r in judged) for p in PANELS},
        "one_panel_runs": sum(1 for r in judged if r["scored_panels"] != list(PANELS)),
        "code_quality": mean_se(r["code_quality"] for r in judged), "reviewed_score": mean_se(r["reviewed_score"] for r in judged),
        "intent_recovery": mean_se(r["intent_recovery"] for r in judged if r["intent_recovery"] is not None),
        "intent_recovery_redistributed_runs": redistributed,
        "readability": mean_se(panel_mean(r, "readability") for r in judged),
        "maintainability": mean_se(panel_mean(r, "maintainability") for r in judged),
        "by_panel": {p: mean_se(r["panels"][p]["reviewed_score"] for r in judged) for p in PANELS},
        "functional": mean_se(100 * r["functional"] for r in judged), "functional_all_runs": mean_se(100 * r["functional"] for r in rows),
        "automated_quality": mean_se(100 * r["automated_quality"] for r in judged), "security": mean_se(100 * r["security"] for r in judged),
        "passed": sum(r["functional"] == 1 for r in judged), "passed_all_runs": sum(r["functional"] == 1 for r in rows),
        "hidden_behaviours_fixed": sum(r["hidden_behaviours_fixed"] for r in rows), "hidden_behaviours": sum(r["hidden_behaviours"] for r in rows),
        "minutes": mean_se(r["duration_s"] / 60 for r in rows), "minutes_median": statistics.median(r["duration_s"] / 60 for r in rows),
        "priced_runs": 0, "usd": None, "raw_tokens": None, "output_tokens": None, "cli_versions": {CLI_LABEL: len(rows)},
        "kiro_credits": mean_se(r["kiro_credits"] for r in rows), "kiro_credits_total": sum(r["kiro_credits"] for r in rows),
        "model_requests": mean_se(r["model_requests"] for r in rows), "request_cap_runs": sum(r["solver_subtype"] == "max_turns" for r in rows),
    }
    entry = summary["groups"][f"{MODEL}/{EFFORT}"]
    assert g["n"] == entry["n"] == entry["composite_v3"]["n"] == 19 and g["intent_recovery_redistributed_runs"] == entry["l2_redistributed"]
    for field, key in (("combined_33", "composite_v3"), ("code_quality", "code_quality"), ("reviewed_score", "l1"), ("intent_recovery", "l2")):
        assert g[field]["n"] == entry[key]["n"], field
        assert abs(g[field]["mean"] - entry[key]["mean"]) < 1e-9 and abs(g[field]["se"] - entry[key]["se"]) < 1e-9, field
    for p in PANELS:
        assert g["by_panel"][p]["n"] == entry["by_panel"][p]["n"]
        assert abs(g["by_panel"][p]["mean"] - entry["by_panel"][p]["mean"]) < 1e-9 and abs(g["by_panel"][p]["se"] - entry["by_panel"][p]["se"]) < 1e-9
    # The harness card's table carries the same figures.
    t = table[NAMES[MODEL]]
    assert (t["effort"], int(t["n"]), int(t["judged"]), int(t["passed"]), t["protocol"]) == (EFFORT, g["runs"], g["n"], g["passed_all_runs"], PROTOCOL_ID)
    for column, value in (("combined", g["combined_33"]["mean"]), ("combined_se", g["combined_33"]["se"]),
                          ("combined_unjudged_zero", g["combined_unjudged_zero"]["mean"]), ("code_quality", g["code_quality"]["mean"]),
                          ("minutes", g["minutes"]["mean"]), ("kiro_credits_per_task", g["kiro_credits"]["mean"])):
        assert abs(float(t[column]) - value) <= 5e-5, column
    groups = [g]
    FINAL_CHECKS(groups)
    save("groups.json", groups)

    with SCORES.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["model", "effort", "n", "runs", "combined_33", "combined_33_se", "combined_unjudged_zero", "combined_20_profile",
                         "combined_sol_only", "combined_grok_only", "code_quality", "code_quality_se", "reviewed_score", "intent_recovery",
                         "intent_recovery_redistributed_runs", "readability", "maintainability", "sol_reviewed", "grok_reviewed", "functional",
                         "automated_quality", "security", "passed_of_23", "hidden_behaviours_fixed", "hidden_behaviours", "mean_minutes",
                         "mean_minutes_se", "median_minutes", "mean_kiro_credits", "total_kiro_credits", "cli_version"])
        writer.writerow([NAMES[MODEL], EFFORT, g["n"], g["runs"], f'{g["combined_33"]["mean"]:.4f}', f'{g["combined_33"]["se"]:.4f}',
                         f'{g["combined_unjudged_zero"]["mean"]:.4f}', f'{g["combined_20_profile"]["mean"]:.4f}',
                         f'{g["combined_single_judge"]["sol"]["mean"]:.4f}', f'{g["combined_single_judge"]["grok"]["mean"]:.4f}',
                         f'{g["code_quality"]["mean"]:.4f}', f'{g["code_quality"]["se"]:.4f}', f'{g["reviewed_score"]["mean"]:.4f}',
                         f'{g["intent_recovery"]["mean"]:.4f}', g["intent_recovery_redistributed_runs"], f'{g["readability"]["mean"]:.4f}',
                         f'{g["maintainability"]["mean"]:.4f}', f'{g["by_panel"]["sol"]["mean"]:.4f}', f'{g["by_panel"]["grok"]["mean"]:.4f}',
                         f'{g["functional"]["mean"]:.4f}', f'{g["automated_quality"]["mean"]:.4f}', f'{g["security"]["mean"]:.4f}',
                         g["passed_all_runs"], g["hidden_behaviours_fixed"], g["hidden_behaviours"], f'{g["minutes"]["mean"]:.4f}',
                         f'{g["minutes"]["se"]:.4f}', f'{g["minutes_median"]:.4f}', f'{g["kiro_credits"]["mean"]:.4f}',
                         f'{g["kiro_credits_total"]:.4f}', CLI_LABEL])

    save("economics.json", {
        "scope": "Solver inference only. Kiro reports plan credits, not tokens, and Amazon publishes no per-token price for Ergo in Kiro, so no "
                 "run is priced: cost and tokens are unavailable, not zero. Kiro credits and minutes are reported instead. Judging is excluded.",
        "pricing": None,
        "plan": PLAN,
        "groups": [{"model": MODEL, "effort": EFFORT, "n": g["runs"], "usd": None, "raw_tokens": None, "output_tokens": None,
                    "kiro_credits": g["kiro_credits"], "kiro_credits_total": g["kiro_credits_total"], "model_requests": g["model_requests"],
                    "minutes": g["minutes"]}],
        "totals": {MODEL: {"runs": len(rows), "usd": None, "raw_tokens": None, "kiro_credits": g["kiro_credits_total"],
                           "kiro_credits_discarded": discarded_usage["credits"],
                           "solver_hours": sum(r["duration_s"] for r in rows) / 3600}},
        "limitations": [
            "No list price and no token counts: the board shows Ergo on its Minutes view only.",
            "Kiro marks Ergo Experimental and meters it at 1.2 times the standard credit rate; credits are plan units, not dollars.",
            "Credits and minutes cover all 23 scored runs, judged or not. The discarded first hedgecore attempt (max_tokens stop) used "
            f"{discarded_usage['credits']:.1f} credits and is reported beside the total, not in it.",
        ],
        "comparison_sha256": digest(comparison_path),
        "note": "Per-run credits are in runs.json (kiro_credits, model_requests). Judging is excluded.",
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
    assert completed[0].startswith("2026-12-06T15:3") and completed[-1].startswith("2026-12-06T17:0"), (completed[0], completed[-1])
    assert summary["generated_at"].startswith("2026-12-06T17:43")
    save("judge-protocols.json", {
        "scored_panel": public_reviewers, "judge_names": JUDGES,
        "protocol_id": PROTOCOL_ID, "protocol_sha256": digest(out / "protocol.json"),
        "same_as_published": "rubric, system text, pair, probe and match instructions, schemas, seed, repeats, gate allowance, weights, "
                             "retry rule and control hashes equal the published v3.24 and v3.27 records; Sol's model, effort, Codex version, "
                             "launcher hash, timeout, prompt delivery, system prompt and identity equal v3.27's Sol seat; Grok's settings and "
                             "Cursor pin equal v3.24's",
        "amends": protocol["amends"], "system": protocol["system"], "rubric": protocol["rubric"],
        "pair_instruction": protocol["pair_instruction"], "probe_instruction": protocol["probe_instruction"],
        "match_instruction": protocol["match_instruction"], "schemas": protocol["schemas"], "weights": protocol["weights"],
        "gate_allowance": protocol["gate_allowance"], "repeats": protocol["repeats"], "seed": protocol["seed"],
        "single_panel_rule": protocol["single_panel_rule"], "invalid_response_retries": protocol["invalid_response_retries"],
        "control_source_hashes": protocol["control_source_hashes"],
        "population": {"description": protocol["population"]["description"], "cells": protocol["population"]["cells"],
                       "excluded": [{k: v for k, v in x.items() if k not in ("reason",)} | {"reason": NOT_JUDGED_NOTE[NOT_JUDGED[x["task"]]]}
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
        "second_attempt_note": "Grok's probe of submission-008 was valid on its second attempt; Sol's match of submission-005 failed both "
                               "attempts the same way and was published through the frozen one-based departure index rule",
        "unpublished": [],
        "operator_recoveries": [{"panel": "sol", "stage": "match", "submission": "submission-005", "method": recovery["method"],
                                 "source_attempt": recovery["source_attempt"]}],
        "one_panel": [],
        "quota_stops": None,
        "earlier_round": {"protocol": "code-quality-maintenance-v3.34", "judges": "Muse Spark 1.3 and Grok 4.6",
                          "outcome": "stopped on its first Muse calibration call when Meta's API returned 402 (billing verification "
                                     "failed); no call was counted and Grok had not started. v3.35 seats GPT-6.1 Sol in Muse's place and "
                                     "changes nothing else."},
        "round": {"tag": JUDGING_TAG, "commit": JUDGING_COMMIT},
        "judging_window_utc": {"chain": "2026-12-06T15:32Z to 2026-12-06T17:43Z, from the operator's chain log",
                               "first_sol_call_completed": completed[0], "last_sol_call_completed": completed[-1],
                               "note": "GPT-6.1 Sol's calls record a completion time; Grok 4.6's, through Cursor, do not",
                               "summary_generated": summary["generated_at"]},
    })

    # The card is copied byte for byte from the harness, and its comparator rows equal this site's board as rebuilt.
    for name, target in CARDS.items():
        assert target.read_bytes() == (results / name).read_bytes(), name
    card = read(results / f"{CARD_STEM}.json")
    assert card["final"] and card["png_sha256"] == digest(results / f"{CARD_STEM}.png")
    assert card["sources"]["v3.35_summary_sha256"] == digest(out / "summary.json")
    with (SITE / "assets/data/swe-v4-board.csv").open(newline="") as handle:
        board = {(r["model"], r["effort"]): r for r in csv.DictReader(handle)}
    compared = [r for name, r in table.items() if name != NAMES[MODEL]]
    assert {r["model"] for r in compared} == set(COMPARATORS)
    for r in compared:
        board_name, effort = COMPARATORS[r["model"]]
        b = board[board_name, effort]
        assert r["effort"] == effort and b["best_effort"] == "True", r["model"]
        assert (int(r["judged"]), int(r["passed"])) == (int(b["n"]), int(b["passed"])) and r["protocol"] == b["protocol"], r["model"]
        for column, source in (("combined", "combined_33"), ("combined_se", "combined_33_se"), ("code_quality", "code_quality"),
                               ("minutes", "mean_minutes")):
            assert abs(float(r[column]) - float(b[source])) <= 5e-5, (r["model"], column)

    save("provenance.json", {
        "source_artifacts_sha256": {
            **{f"v3.35/{f}": digest(out / f) for f in ("summary.json", "protocol.json", "private-manifest.json", "calibration-sol.json",
                                                       "calibration-grok.json")},
            **{name: digest(results / name) for name in ("comparison.json", f"{CARD_STEM}.csv", f"{CARD_STEM}.json", f"{CARD_STEM}.png")},
            "suite.lock.json": digest(root / LOCK),
            "ergo-kiro.launch.sh": digest(root / LAUNCHER),
        },
        "export_checks": ["23 solver summaries in the column folder, one per task, no orphan attempt folder; the sweep log shows the column "
                          "complete on its second attempt, which reran hedgecore after the first attempt's max_tokens stop",
                          "every run is kiro:amazon-ergo on Kiro CLI 3.8.1 (Kiro Pro+) from bench/2026-12-03-amazon-ergo-frontier-v4-default "
                          "with a clean source block and every task hash equal to the frozen suite lock; Kiro recorded amazon-ergo as the "
                          "served model and no effort level in any session",
                          "every integrity audit: no web, no benchmark data or answer-key paths, not contaminated",
                          "each run's Kiro credits equal its Kiro usage record and its population receipt, whose stream hash equals the "
                          "archived stream; no run reports tokens or a cost",
                          "four runs not judged, as the population record excludes them: three stopped at Kiro's 300-request cap "
                          "(max_turn_requests, unfinished) and one changed no source file",
                          "the population record's hash and the manifest's hash equal the ones frozen in the protocol, and every judged "
                          "run's summary hash equals its manifest entry",
                          "rubric, prompts, schemas, seed, repeats, gate allowance, weights, retry rule and control hashes equal the published "
                          "v3.24 and v3.27 records; Sol's seat equals v3.27's and its Codex launcher and native hashes match the pins; Grok's "
                          "settings equal v3.24's and the recovered v3.3 protocol, whose hash matches the published value; the Cursor pin names "
                          "version 2026.10.01-e373342 and its frozen directory digest, recomputed on this host when present",
                          "both judges passed calibration under v3.35 on all 20 gates without the allowance; no reviewer fallback; every "
                          "selected Grok call records the accepted display rename",
                          "no operator marker and no quota stop; one recovery, Sol's match of submission-005, by the frozen one-based index "
                          "rule; each second attempt follows a first attempt the frozen validator rejected",
                          "per-row Code quality, both combined scores and each judge's single-judge score recomputed and matched to the "
                          "frozen summary; the column's means and standard errors, per-judge means included, matched to the summary's group",
                          "combined score, its standard error, the unjudged-as-0 figure, Code quality, tasks passed, minutes and credits "
                          "matched to the harness card table; the card is byte-identical to the harness copy and its record names this "
                          "summary; its four comparator rows equal the published board rows",
                          "no dashes, NUL characters or host paths in exported text"],
        "limits": ["Kiro withdrew Ergo's effort levels during the sweep; this is one column at Kiro's default, not an effort curve. The "
                   "Low and Medium runs made before the withdrawal are unpublished.",
                   "No cost and no tokens: Kiro reports plan credits only.",
                   "Ergo's Code quality is the mean of GPT-6.1 Sol and Grok 4.6; most recent columns were judged by Muse Spark 1.3 and "
                   "Grok 4.6, and Claude Fable 5.2 and Grok 4.7 by Muse Spark 1.3 and GPT-6.1 Sol.",
                   "The sweep ran through Kiro CLI 3.8.1 pinned by version; it cannot pin what Amazon serves under the model id.",
                   "Frontier Code quality is the reviewed layer plus intent recovery and is never compared with Routine v1 Code quality.",
                   "One attempt per task, on the owner's Mac, local sandbox, flat 3-hour task bound, one task at a time; hedgecore's first "
                   "attempt ended on an ungraded stop and was rerun."],
        "publication_scope": "Per-run scores, per-panel sub-scores, aggregates, judge protocol text, calibration verdicts and control means, "
                             "integrity-audit verdicts, Kiro credits and model requests.",
        "withheld": ["raw prompts and responses", "submitted patches and reconstructed sources", "quirk answer keys (they describe hidden-test behaviour)",
                     "reviewer session identifiers and usage receipts", "solver event streams and Kiro session records", "host binary paths"],
        "integrity_limit": "Hash checks bind the export to frozen files; they do not prove that judges were unbiased or that no training overlap exists.",
    })
    print(DEST, len(rows), "runs;", len(groups), "groups")


# The summary's figures as the report prints them.
PUBLISHED = {"combined": 85.11, "se": 2.82, "unjudged_zero": 70.31, "code_quality": 77.86, "passed": 14, "judged": 19,
             "sol": 78.84, "grok": 73.14, "minutes": 26.5, "credits": 1637.3}


def FINAL_CHECKS(groups):  # noqa: N802
    (g,) = groups
    assert (round(g["combined_33"]["mean"], 2), round(g["combined_33"]["se"], 2), round(g["combined_unjudged_zero"]["mean"], 2),
            round(g["code_quality"]["mean"], 2)) == (PUBLISHED["combined"], PUBLISHED["se"], PUBLISHED["unjudged_zero"], PUBLISHED["code_quality"])
    assert (g["passed_all_runs"], g["n"], g["one_panel_runs"], g["request_cap_runs"]) == (PUBLISHED["passed"], PUBLISHED["judged"], 0, 3)
    assert (round(g["by_panel"]["sol"]["mean"], 2), round(g["by_panel"]["grok"]["mean"], 2)) == (PUBLISHED["sol"], PUBLISHED["grok"])
    assert round(g["minutes"]["mean"], 1) == PUBLISHED["minutes"] and round(g["kiro_credits_total"], 1) == PUBLISHED["credits"]


if __name__ == "__main__":
    main()
