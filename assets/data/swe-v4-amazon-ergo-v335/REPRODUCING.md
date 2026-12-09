# Reproducing the published record

## Recompute the measurements without model calls

From the website repository root:

```sh
python3 -m unittest discover -s scripts -p 'test_swe_v4_v335.py'
python3 scripts/check_benchmark_index.py
python3 scripts/build_swe_v4_board.py --check
```

The first command needs Python 3.10 or newer and its standard library. It
recomputes every judged run's Code quality, both combined scores and each
judge's single-judge combined score from the stored factors and both judges'
sub-scores, rebuilds the column's aggregate, the unjudged-as-0 figure and
their standard errors, checks that the four unjudged runs carry no judge
score and the reasons recorded for them, sums the Kiro credits, checks that
no run carries tokens or a cost, checks the hidden-behaviour counts,
integrity verdicts, Kiro version and task hashes, checks the flat CSVs and
the report page tables against them, checks the calibration verdicts, the
call record and the one recovery, checks the comparison rows on the page
against the published board, pins the card image by hash, and checks that no
dash characters or host paths appear in the published text. None of these
commands contacts a provider.

## Inspect the protocol and the code that ran it

All of the following live in the VulcanBench harness repository.

- [Protocol document with amendments v3.1 to v3.35](https://github.com/morganlinton/VulcanBench/blob/main/docs/judging/code-quality-maintenance-v3.md)
- [Decision log: Amazon Ergo in Kiro CLI 3.8.1 (2026-12-01), its one default column and the hedgecore rerun amendment (2026-12-03)](https://github.com/morganlinton/VulcanBench/blob/main/docs/DECISIONS.md)
- [Operations log](https://github.com/morganlinton/VulcanBench/blob/main/docs/judging/maintenance-v3-operations.md), whose v3.34 and v3.35 sections record the stopped round, the judging window, the calibration results, the display renames, the retries and the recovery
- [Plain-language system summary](https://github.com/morganlinton/VulcanBench/blob/main/docs/judging/maintenance-v3-system-summary.md)
- [The ten calibration controls and their verifier](https://github.com/morganlinton/VulcanBench/tree/main/docs/judging/controls-v3)
- [The v3.35 runner](https://github.com/morganlinton/VulcanBench/blob/main/harness/maintenance_review_v335.py), which reuses the frozen [v3 implementation](https://github.com/morganlinton/VulcanBench/blob/main/harness/maintenance_review_v3.py), and the [operator wrapper](https://github.com/morganlinton/VulcanBench/blob/main/harness/maintenance_review_v3_resume.py) with its retry, quota, display-rename, recovery and invalidation rules
- [Kiro adapter](https://github.com/morganlinton/VulcanBench/blob/main/harness/agent/kiro_cli.py): the Kiro invocation, its custom agent, stop reasons and the credit record
- [Population builder](https://github.com/morganlinton/VulcanBench/blob/main/scripts/cii-v4-board/build_ergo_population.py) and [card generator](https://github.com/morganlinton/VulcanBench/blob/main/scripts/cii-v4-board/make_ergo_vs_frontier_card.py)
- [Population record, card and its table](https://github.com/morganlinton/VulcanBench/tree/main/docs/results/swe-v4-amazon-ergo-2026-12)
- [Score composition](https://github.com/morganlinton/VulcanBench/blob/main/harness/evaluator/reviewed_score.py)

`judge-protocols.json` in this folder carries the exact rubric, system text,
probe and match instructions and schemas as frozen, with the SHA-256 of the
protocol file, the judge settings and binary pins, the Cursor pin, the
display-rename record, counted calls, second attempts with their causes, the
recovery and the stopped v3.34 round. `provenance.json` carries the hashes of
the frozen summary, manifest, calibration files, population record, card and
its table, sweep launcher and suite lock the export was built from and
checked against. The export script, `scripts/export_swe_v4_v335_evidence.py`,
recomputes every row from the frozen summary and run summaries and refuses to
write if any value differs from them, from the harness card table, or, for
the card's comparison rows, from the published board.

## Run a new judging pass

Judging needs the private run archive (patches and reconstructed sources) and
the quirk answer keys, which are not published because they describe
hidden-test behaviour. With those, the recorded invocation shape was:

```sh
python3 scripts/cii-v4-board/build_ergo_population.py
python3 -m harness.maintenance_review_v335 prepare
export VB_MAINT_MODULE=harness.maintenance_review_v335
for panel in sol grok; do python3 -m harness.maintenance_review_v3_resume calibrate --panel $panel; done
for panel in sol grok; do
  python3 -m harness.maintenance_review_v3_resume run --panel $panel
  python3 -m harness.maintenance_review_v3_resume probe --panel $panel
done
python3 -m harness.maintenance_review_v335 summarize
```

The stages ran one after another in one chain, stopping at the first failed
stage. The runner refuses to start unless the code and protocol document
hashes match its frozen `protocol.json`. New judge calls consume subscription
quota and will not reproduce the exact saved responses.
