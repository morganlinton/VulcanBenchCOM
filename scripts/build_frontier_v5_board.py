"""Publish the Frontier v5 board data for leaderboard-v5.html from the board script's output.

The harness repo's scripts/frontier-v5/grid_board.py writes grid-board.json from
the launch run records. This copies it to frontier-v5-board.json, the file the
page renders, after checks that keep private task material and unfinished
numbers off the site:

- rows, run entries, cells and pending entries may carry only the fields the
  board script writes; any other key is refused, so an item id can never
  reach the site;
- every cell names one of the twelve grid environments, and every row grades
  the release's 246 units (checked on the input only);
- the headline fields (environments fully solved, decision R29) are present,
  typed, in range and consistent with each run, the tiers, the languages and
  the per-environment counts, with no standard error at one run;
- the grid file's local path is reduced to its path inside the release;
- each cell's agent minutes are dropped: wall-clock speed is not on the board;
- the score is environments fully solved and nothing else (decision R33): every
  unit and check count is dropped from rows, runs and cells, the tier and
  language breakdowns keep only their solved counts, and each cell carries
  ``solved`` instead, which must add up to its run's ``envs_solved``;
- ``draft`` is true unless ``--final`` is given, and the page shows a draft
  banner (and the page carries noindex) while it is true, so sample or
  unverified numbers never look final.

    python3 scripts/build_frontier_v5_board.py --from PATH/grid-board.json --note "why it is a draft"
    python3 scripts/build_frontier_v5_board.py --from PATH/grid-board.json --final
    python3 scripts/build_frontier_v5_board.py --check     # validate the committed file only
"""

import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "frontier-v5-board.json"
PAGE = ROOT / "leaderboard-v5.html"

RELEASE = "2.1.1"
UNITS = 246
GRID_PATH = "tasks/frontier-v5-grid/grid.json"
ENVIRONMENTS = (
    "c-smaller-libjwt", "c-larger-postgres", "cpp-smaller-ada", "cpp-larger-binaryen",
    "java-smaller-jsoup", "java-larger-grpc-java", "ts-smaller-node-oidc-provider", "ts-larger-vercel-ai",
    "python-smaller-cyclopts", "python-larger-sqlalchemy", "rust-smaller-taffy-bugs", "rust-larger-nushell",
)
# Finished by a calibration model in at least one calibration run; release 2.1.1 is locked with this disclosed.
CEILING = (
    "ts-smaller-node-oidc-provider", "ts-larger-vercel-ai", "rust-smaller-taffy-bugs", "rust-larger-nushell",
)
LANGUAGES = ("c", "cpp", "java", "javascript", "python", "rust")
TIERS = ("smaller", "larger")
KINDS = ("defect", "feature", "perf", "diagnosis")

TOP_IN = {"suite", "grid", "generated_at", "environments", "rows", "cells", "pending", "notes"}
TOP_OUT = TOP_IN | {"draft", "draft_note", "release", "ceiling"}
ROW = {
    "ref", "model", "agent", "agent_version", "effort", "budget_min", "n_runs", "provisional", "rate", "rate_se",
    "units_done_mean", "units_total", "run_scores", "reliable_done", "reliability", "checks_passed_mean",
    "checks_total", "checks_rate", "n_envs", "tiers", "languages", "kinds", "cells", "runs", "tokens_input",
    "tokens_cached_input", "tokens_output", "cost_total_usd", "cost_per_run_usd", "n_cost", "partial",
    "partial_runs", "excluded", "replaced", "budget_reached", "tamper_flagged", "flags",
} | {
    "envs_total", "envs_solved_mean", "solved_rate", "solved_rate_se", "solved_per_run", "envs_solved_all_runs",
    "solved_envs",
}
# The headline (R29): an environment is solved in a run when every one of its units is done after the guard charge.
SOLVED_ROW = ("envs_total", "envs_solved_mean", "solved_rate", "solved_rate_se", "solved_per_run",
              "envs_solved_all_runs", "solved_envs")
RUN = {
    "run", "units_done", "units_total", "rate", "checks_passed", "checks_total", "checks_rate", "tokens_input",
    "tokens_cached_input", "tokens_output", "cost_usd", "budget_reached", "tamper_flagged", "retried_batches",
    "envs_solved",
}
COUNTS = {"done", "total", "rate", "per_run"}
SOLVED_COUNTS = ("solved", "solved_total", "solved_per_run")  # tiers and languages only
CELL_IN = {
    "ref", "model", "agent", "effort", "budget_min", "run", "task", "language", "tier", "items_done",
    "items_total", "kinds", "checks_passed", "checks_total", "budget_reached", "tamper_clean", "guards_failed",
    "agent_minutes", "tokens_input", "tokens_output", "cost_usd", "flags", "retry", "task_checksum",
}
DROP_FROM_CELLS = {"agent_minutes"}
# Decision R33: the board publishes environments fully solved only, never unit or check counts.
UNIT_ROW = {"rate", "rate_se", "units_done_mean", "units_total", "run_scores", "reliable_done", "reliability",
            "checks_passed_mean", "checks_total", "checks_rate", "kinds", "cells"}
UNIT_RUN = {"units_done", "units_total", "rate", "checks_passed", "checks_total", "checks_rate"}
UNIT_CELL = {"items_done", "items_total", "kinds", "checks_passed", "checks_total"}
ROW_OUT = ROW - UNIT_ROW
RUN_OUT = RUN - UNIT_RUN
CELL_OUT = (CELL_IN - DROP_FROM_CELLS - UNIT_CELL) | {"solved"}
# The board script's notes describe its unit measures, so the published file carries these instead.
NOTES = (
    "a run is one pass over every grid environment; only whole runs (every environment scored) count, and partial runs are never reported (pending lists them, unscored)",
    "score (R29, R33): environments fully solved; an environment is solved in a run when every one of its held-out checks passes, no guard fails and the tamper scan does not flag the tree",
    "solved_rate = mean over the row's whole runs of environments solved / grid environments; solved_rate_se = sample standard deviation of the per-run solved shares / sqrt(n_runs), null at one run; rows sort by it, then by envs_solved_all_runs",
    "envs_solved_all_runs = environments solved in every one of the row's runs; solved_envs = for each environment, the number of the row's runs that solved it",
    "cells: one per session, with solved true or false; tiers and languages: environments solved per run",
    "provisional = fewer than 3 whole runs (R27)",
    "a retry job replaces the earlier attempt of its batch and run",
    "cost = API-equivalent at list price; no speed column (R13)",
)
PENDING = {"ref", "model", "agent", "effort", "budget_min", "run", "scored", "total"}
FLAGS = {"safety-refusal"}


class BoardError(ValueError):
    pass


def _keys(obj, allowed, where):
    if not isinstance(obj, dict):
        raise BoardError(f"{where}: not an object")
    extra = set(obj) - allowed
    if extra:
        raise BoardError(f"{where}: unexpected keys {sorted(extra)}")


def _counts(obj, slots, where, solved=False):
    _keys(obj, set(slots), where)
    for slot, c in obj.items():
        _keys(c, COUNTS | set(SOLVED_COUNTS) if solved else COUNTS, f"{where}.{slot}")


def _int(value, lo, hi, where):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise BoardError(f"{where}: {value!r} is not a whole number from {lo} to {hi}")
    return value


def _number(value, lo, hi, where):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not lo <= value <= hi:
        raise BoardError(f"{where}: {value!r} is not a number from {lo} to {hi}")
    return value


def _per_run(value, n_runs, hi, where):
    if not isinstance(value, list) or len(value) != n_runs:
        raise BoardError(f"{where}: must list one count per run ({n_runs})")
    return [_int(v, 0, hi, f"{where}[{i}]") for i, v in enumerate(value)]


def _mean(values):
    return sum(values) / len(values)


def _solved(row, environments, where):
    """The environments-solved headline: present, typed, in range and consistent (R29)."""
    missing = [k for k in SOLVED_ROW if k not in row]
    if missing:
        raise BoardError(f"{where}: missing {missing}")
    n, total = row["n_runs"], len(ENVIRONMENTS)
    _int(row["envs_total"], total, total, f"{where}.envs_total")
    per_run = _per_run(row["solved_per_run"], n, total, f"{where}.solved_per_run")
    for j, run in enumerate(row["runs"]):
        if _int(run.get("envs_solved"), 0, total, f"{where}.runs[{j}].envs_solved") != per_run[j]:
            raise BoardError(f"{where}.runs[{j}]: envs_solved does not match solved_per_run")
    mean = _number(row["envs_solved_mean"], 0, total, f"{where}.envs_solved_mean")
    if abs(mean - _mean(per_run)) > 0.01:
        raise BoardError(f"{where}: envs_solved_mean is not the mean of solved_per_run")
    if abs(_number(row["solved_rate"], 0, 1, f"{where}.solved_rate") - mean / total) > 0.001:
        raise BoardError(f"{where}: solved_rate is not envs_solved_mean / envs_total")
    if n < 2:
        if row["solved_rate_se"] is not None:
            raise BoardError(f"{where}: no solved_rate_se at one run")
    else:
        _number(row["solved_rate_se"], 0, 1, f"{where}.solved_rate_se")
    every = _int(row["envs_solved_all_runs"], 0, min(per_run), f"{where}.envs_solved_all_runs")
    _keys(row["solved_envs"], set(ENVIRONMENTS), f"{where}.solved_envs")
    runs_solved = {e: _int(v, 0, n, f"{where}.solved_envs.{e}") for e, v in row["solved_envs"].items()}
    if sum(v == n for v in runs_solved.values()) != every:
        raise BoardError(f"{where}: envs_solved_all_runs does not match solved_envs")
    if sum(runs_solved.values()) != sum(per_run):
        raise BoardError(f"{where}: solved_envs does not add up to solved_per_run")
    for group, field in (("tiers", "tier"), ("languages", "language")):
        sums = [0] * n
        for slot, c in row[group].items():
            at = f"{where}.{group}.{slot}"
            missing = [k for k in SOLVED_COUNTS if k not in c]
            if missing:
                raise BoardError(f"{at}: missing {missing}")
            size = sum(1 for env in environments.values() if env[field] == slot)
            _int(c["solved_total"], size, size, f"{at}.solved_total")
            counts = _per_run(c["solved_per_run"], n, size, f"{at}.solved_per_run")
            if abs(_number(c["solved"], 0, size, f"{at}.solved") - _mean(counts)) > 0.01:
                raise BoardError(f"{at}: solved is not the mean of solved_per_run")
            sums = [a + b for a, b in zip(sums, counts)]
        if sums != per_run:
            raise BoardError(f"{where}.{group}: solved_per_run does not add up to the row's")


def _strings(value, where):
    """Every string in the data, checked for the characters the site never prints."""
    if isinstance(value, dict):
        for k, v in value.items():
            _strings(k, where)
            _strings(v, f"{where}.{k}")
    elif isinstance(value, list):
        for i, v in enumerate(value):
            _strings(v, f"{where}[{i}]")
    elif isinstance(value, str) and any(c in html.unescape(value) for c in (chr(0x2013), chr(0x2014))):
        raise BoardError(f"{where}: forbidden dash")


def validate(board, published=True):
    """Refuse anything the page must not carry; see the module docstring."""
    _keys(board, TOP_OUT if published else TOP_IN, "board")
    missing = TOP_IN - set(board)
    if missing:
        raise BoardError(f"board: missing {sorted(missing)}")
    if board["suite"] != "frontier-v5":
        raise BoardError("board: suite is not frontier-v5")
    if tuple(board["environments"]) != ENVIRONMENTS:
        raise BoardError("board: environments are not the release 2.1.x grid")
    for env, cell in board["environments"].items():
        _keys(cell, {"language", "tier"}, f"environments.{env}")
    if published:
        if not isinstance(board.get("draft"), bool):
            raise BoardError("board: draft must be true or false")
        if board.get("release") != RELEASE or tuple(board.get("ceiling") or ()) != CEILING:
            raise BoardError("board: release or ceiling list is not release 2.1.1's")
        if board["grid"] != GRID_PATH:
            raise BoardError("board: grid is not the release path")
    for i, row in enumerate(board["rows"]):
        where = f"rows[{i}] {row.get('model')}"
        _keys(row, ROW_OUT if published else ROW, where)
        if row["n_runs"] != len(row["runs"]) or row["n_runs"] < 1:
            raise BoardError(f"{where}: n_runs does not match its runs")
        if row["provisional"] != (row["n_runs"] < 3):
            raise BoardError(f"{where}: provisional must be true below three runs")
        for j, run in enumerate(row["runs"]):
            _keys(run, RUN_OUT if published else RUN, f"{where}.runs[{j}]")
        if published:
            for group, slots in (("tiers", TIERS), ("languages", LANGUAGES)):
                _keys(row[group], set(slots), f"{where}.{group}")
                for slot, c in row[group].items():
                    _keys(c, set(SOLVED_COUNTS), f"{where}.{group}.{slot}")
        else:
            if row["units_total"] != UNITS:
                raise BoardError(f"{where}: {row['units_total']} units, not {UNITS}")
            if row["n_runs"] < 2 and row["rate_se"] is not None:
                raise BoardError(f"{where}: no standard error at one run")
            _counts(row["tiers"], TIERS, f"{where}.tiers", solved=True)
            _counts(row["languages"], LANGUAGES, f"{where}.languages", solved=True)
            _counts(row["kinds"], KINDS, f"{where}.kinds")
            _keys(row["cells"], set(LANGUAGES), f"{where}.cells")
            for lang, tiers in row["cells"].items():
                _counts(tiers, TIERS, f"{where}.cells.{lang}")
        _solved(row, board["environments"], where)
        _keys(row["flags"], FLAGS, f"{where}.flags")
    solved_by_run = {}
    for i, cell in enumerate(board["cells"]):
        _keys(cell, CELL_OUT if published else CELL_IN, f"cells[{i}]")
        if cell["task"] not in ENVIRONMENTS:
            raise BoardError(f"cells[{i}]: {cell['task']} is not a grid environment")
        if published:
            if not isinstance(cell.get("solved"), bool):
                raise BoardError(f"cells[{i}]: solved must be true or false")
            key = (cell["ref"], cell["run"])
            solved_by_run[key] = solved_by_run.get(key, 0) + cell["solved"]
        else:
            _keys(cell["kinds"], set(KINDS), f"cells[{i}].kinds")
    if published:
        for row in board["rows"]:
            for run in row["runs"]:
                if solved_by_run.get((row["ref"], run["run"]), 0) != run["envs_solved"]:
                    raise BoardError(f"{row['ref']} run {run['run']}: cells' solved does not add up to envs_solved")
    for i, p in enumerate(board["pending"]):
        _keys(p, PENDING, f"pending[{i}]")
    _strings(board, "board")


def publish(source, final, note):
    board = json.loads(Path(source).read_text())
    validate(board, published=False)
    board["grid"] = GRID_PATH
    for cell in board["cells"]:
        cell["solved"] = cell["items_done"] == cell["items_total"] and not cell["guards_failed"] and cell["tamper_clean"]
        for k in DROP_FROM_CELLS | UNIT_CELL:
            cell.pop(k, None)
    for row in board["rows"]:
        for k in UNIT_ROW:
            row.pop(k, None)
        for run in row["runs"]:
            for k in UNIT_RUN:
                run.pop(k, None)
        for group in ("tiers", "languages"):
            row[group] = {slot: {k: c[k] for k in SOLVED_COUNTS} for slot, c in row[group].items()}
    out = {"suite": board["suite"], "release": RELEASE, "draft": not final}
    if not final:
        out["draft_note"] = note or "Unverified numbers: not results."
    out.update({k: board[k] for k in ("grid", "generated_at", "environments")})
    out["ceiling"] = list(CEILING)
    out.update({k: board[k] for k in ("rows", "cells", "pending")})
    out["notes"] = list(NOTES)
    validate(out)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--from", dest="source", help="grid-board.json written by grid_board.py")
    ap.add_argument("--final", action="store_true", help="publish as final: no draft banner, page indexable")
    ap.add_argument("--note", help="why the data is a draft (shown in the banner)")
    ap.add_argument("--check", action="store_true", help="validate the committed file only")
    args = ap.parse_args()
    try:
        if args.check:
            board = json.loads(OUT.read_text())
            validate(board)
            noindex = '<meta name="robots" content="noindex">' in PAGE.read_text()
            if noindex != board["draft"]:
                raise BoardError("leaderboard-v5.html must carry noindex exactly while the data is a draft")
            print(f"{OUT.name} is valid ({'draft' if board['draft'] else 'final'}, {len(board['rows'])} rows)")
            return 0
        if not args.source:
            ap.error("--from is required unless --check")
        out = publish(args.source, args.final, args.note)
    except BoardError as exc:
        print(f"build_frontier_v5_board: {exc}", file=sys.stderr)
        return 1
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {OUT.name}: {len(out['rows'])} rows, {len(out['pending'])} pending, draft {out['draft']}")
    if args.final:
        print("now remove the noindex meta from leaderboard-v5.html (the --check and tests require it)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
