# Reproducing the published record

## Recompute the measurements without model calls

From the website repository root:

```sh
python3 -m unittest discover -s scripts -p 'test_swe_v4_v336.py'
python3 scripts/check_benchmark_index.py
python3 scripts/build_swe_v4_board.py --check
```

The first command needs Python 3.10 or newer and its standard library. It
recomputes every judged run's Code quality, both combined scores and each
judge's single-judge combined score from the stored factors and the judges'
sub-scores (GPT-6.1 Sol alone for Extra-high tallycore), rebuilds the five
aggregates, the timeouts-as-0 figures and their standard errors, checks that
the timeout and the unpublished run carry no judge score and the reasons
recorded for them, recomputes every run's API-equivalent cost from its token
counts at the published rates, checks the hidden-behaviour counts, integrity
verdicts, Muse Code version and task hashes, checks the flat CSVs and the
report page tables against them, checks the calibration verdicts, the call
record, both operator markers, the recoveries and the quota stops, checks
the comparison rows on the page against the published board, pins both card
images by hash, and checks that no dash characters or host paths appear in
the published text. None of these commands contacts a provider.

## Inspect the protocol and the code that ran it

All of the following live in the VulcanBench harness repository.

- [Protocol document with amendments v3.1 to v3.36](https://github.com/morganlinton/VulcanBench/blob/main/docs/judging/code-quality-maintenance-v3.md)
- [Decision log: Muse Ember 1.1 in Muse Code 1.4.28 on the subscription sign-in in Standard mode (2026-12-10), the attempt broken by host sleep (2026-12-12) and the v3.36 judges (2026-12-13)](https://github.com/morganlinton/VulcanBench/blob/main/docs/DECISIONS.md)
- [Operations log](https://github.com/morganlinton/VulcanBench/blob/main/docs/judging/maintenance-v3-operations.md), whose v3.36 section records the three judging windows, the calibration results, the two stops, the two operator markers, the display renames, the retries and the recoveries
- [Plain-language system summary](https://github.com/morganlinton/VulcanBench/blob/main/docs/judging/maintenance-v3-system-summary.md)
- [The ten calibration controls and their verifier](https://github.com/morganlinton/VulcanBench/tree/main/docs/judging/controls-v3)
- [The v3.36 runner](https://github.com/morganlinton/VulcanBench/blob/main/harness/maintenance_review_v336.py), which reuses the frozen [v3 implementation](https://github.com/morganlinton/VulcanBench/blob/main/harness/maintenance_review_v3.py), and the [operator wrapper](https://github.com/morganlinton/VulcanBench/blob/main/harness/maintenance_review_v3_resume.py) with its retry, quota, display-rename, recovery and invalidation rules
- [Muse Code adapter](https://github.com/morganlinton/VulcanBench/blob/main/harness/agent/muse_code.py): the Muse Code invocation, its usage record and the API-equivalent pricing
- [Sweep launcher](https://github.com/morganlinton/VulcanBench/blob/main/scripts/cii-v4-board/run_ember_sweep.py), [population builder](https://github.com/morganlinton/VulcanBench/blob/main/scripts/cii-v4-board/build_ember_population.py) and the two card generators, [against Claude Opus 5.5 and GPT-6.2 Sol](https://github.com/morganlinton/VulcanBench/blob/main/scripts/cii-v4-board/make_ember_vs_frontier_card.py) and [beside DeepSeek V4.1 Flash and GPT-6.1 Terra](https://github.com/morganlinton/VulcanBench/blob/main/scripts/cii-v4-board/make_ember_vs_price_peers_card.py)
- [Population record, both cards, their per-level tables and the ten disclosures](https://github.com/morganlinton/VulcanBench/tree/main/docs/results/swe-v4-muse-ember11-2026-12)
- [Score composition](https://github.com/morganlinton/VulcanBench/blob/main/harness/evaluator/reviewed_score.py)

`judge-protocols.json` in this folder carries the exact rubric, system text,
probe and match instructions and schemas as frozen, with the SHA-256 of the
protocol file, the judge settings and binary pins, the Cursor pin, the
display-rename record, counted calls, second attempts with their causes, the
unpublished row, the one-judge row, the recoveries, the quota stops and the
judging windows. `provenance.json` carries the hashes of the frozen summary,
manifest, calibration files, both operator markers, population record, both
cards and their tables, sweep launcher and suite lock the export was built
from and checked against. The export script,
`scripts/export_swe_v4_v336_evidence.py`, recomputes every row from the
frozen summary and run summaries and refuses to write if any value differs
from them, from either harness card table, or, for the cards' comparison
rows, from the published board.

## Run a new judging pass

Judging needs the private run archive (patches and reconstructed sources) and
the quirk answer keys, which are not published because they describe
hidden-test behaviour. With those, the recorded invocation shape was:

```sh
python3 scripts/cii-v4-board/build_ember_population.py
python3 -m harness.maintenance_review_v336 prepare
export VB_MAINT_MODULE=harness.maintenance_review_v336
for panel in sol grok; do python3 -m harness.maintenance_review_v3_resume calibrate --panel $panel; done
for panel in sol grok; do
  python3 -m harness.maintenance_review_v3_resume run --panel $panel
  python3 -m harness.maintenance_review_v3_resume probe --panel $panel
done
python3 -m harness.maintenance_review_v336 summarize
```

The stages ran one after another in one chain, stopping at the first failed
stage. Under v3.36 the chain stopped twice and was resumed on the same call
each time: once when GPT-6.1 Sol's usage window ran out, and once at Grok
4.6's probe of Max codeccore, which the operator then marked invalid by
hand. The runner refuses to start unless the code and protocol document
hashes match its frozen `protocol.json`. New judge calls consume
subscription quota and will not reproduce the exact saved responses.
