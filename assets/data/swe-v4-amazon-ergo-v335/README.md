# VulcanBench Frontier v4: Amazon Ergo under Code quality protocol v3.35

Public record for the December 2026 Amazon Ergo report: 23 solver runs from
the December 3, 2026 Kiro sweep (23 tasks, one attempt per task, as one column
at Kiro's default, through Kiro CLI 3.8.1 on a Kiro Pro+ plan), judged for
Code quality by GPT-6.1 Sol and Grok 4.6 with Code quality at 33% of the
combined score. Functional, lint and complexity, and security measurements
come from the sweep. Ergo passed 14 of the 23 tasks. 19 runs carry a
published Code quality score under v3.35, judged on December 6 from both
judges' reviews; the other 4 are not judged, for the reasons below.

Amazon Ergo 1.0 (`amazon-ergo`) is the first Amazon model on the board. The
Frontier v4 board was archived on December 5, 2026, when the Frontier v5 board
launched; this column was run on request and joins the archived board without
changing any published column.

## Files

| File | What readers can inspect |
|---|---|
| [runs.json](runs.json) | Every run: task, status (judged, request cap or no source change), the four score factors, hidden behaviours fixed, each judge's reviewed score, human readability, maintainability and intent recovery, the combined score under the 33% and prior 20% profiles, the unjudged-as-0 figure and each judge's single-judge score, the judges that count for the run, the one operator recovery, integrity-audit verdicts, Kiro's stop reason, timing, Kiro credits and model requests, CLI version, task hash, the model and effort Kiro recorded, passed quirk families and evidence hash; tokens and cost are null |
| [runs.csv](runs.csv) | The same 23 records flat for spreadsheets |
| [groups.json](groups.json) | The column's aggregate with sample standard errors: per-judge means, pass counts, hidden behaviours fixed, runtime, credits and model requests |
| [calibration.json](calibration.json) | Each judge's calibration verdict under v3.35, every gate value, the allowance rule and control means |
| [judge-protocols.json](judge-protocols.json) | The exact system text, rubric, pair instruction, probe and match instructions, schemas, weights, repeats, seed, allowance rule, retry rule, control source hashes, the v3.35 population record, judge pins, the Cursor pin and display-rename record, counted calls, second attempts with their causes, the operator recovery and the stopped v3.34 round |
| [economics.json](economics.json) | Kiro credits, model requests and minutes, the discarded attempt's credits, and why there is no cost or token figure |
| [provenance.json](provenance.json) | Frozen source hashes, export checks and publication limits |
| [REPRODUCING.md](REPRODUCING.md) | Public arithmetic checks and links to the protocol documents, controls, runner and decision records |
| [Scores CSV](../swe-v4-amazon-ergo-v335-scores.csv) | The aggregate values for spreadsheets |

## Scoring

Per run, with both judges weighted equally:

```
reviewed        = mean(reviewed_score of GPT-6.1 Sol and Grok 4.6)
intent_recovery = mean(intent_recovery of the same judges)
code_quality    = (0.24 * reviewed + 0.09 * intent_recovery) / 0.33
combined_33     = 100 * (0.50 * functional + 0.085 * quality + 0.085 * security + 0.33 * code_quality / 100)
combined_20     = 100 * (0.50 * functional + 0.15 * quality + 0.15 * security + 0.20 * code_quality / 100)
```

`functional`, `quality` (lint and complexity, stored as `automated_quality`)
and `security` are on a 0 to 1 scale and are the values recorded by the
sweep. `combined_20` applies the prior 50/15/15/20 profile to the Code
quality scores for comparison only. `combined_single_judge` recomputes the
combined score with Code quality from one judge alone; it is a sensitivity
figure, not the published score. `combined_unjudged_zero` is the judged
run's combined score, or 0 for a run that was not judged; its mean over all
23 runs is the column's second figure. Group means weight tasks equally.
Standard errors are one sample standard error across tasks.
`hidden_behaviours` counts a task's fail-to-pass hidden tests and
`hidden_behaviours_fixed` the ones the run passed; the 23 tasks test 231 in
all, and Ergo's runs fixed 194.

The reviewed score is the mean of six dimensions each scored 0 to 4, scaled to
100: naming, presentation and intent (human readability) and structure,
changeability and verifiability (maintainability). Intent recovery is the share
of a task's documented specification departures that the judge recovered from
the specification and the code alone, matched against a frozen answer key, with
the denominator limited to departures the submission actually passed tests for.
Every judged run passed at least one quirk family, so no run needed its intent
points moved to the reviewed score. The designed measured-maintenance layer
(12 of the 33 points) is not built; the pre-registered fallback split of 24
reviewed plus 9 intent recovery is in force.

| Effort | Runs | Judged | Combined | SE | Unjudged as 0 | Code quality | Passed of 23 | Behaviours fixed of 231 | Min/task | Credits/task |
|---|---|---|---|---|---|---|---|---|---|---|
| default | 23 | 19 | 85.11 | 2.82 | 70.31 | 77.86 | 14 | 194 | 26.5 | 71.2 |

## The four unjudged runs

- **Request cap (depotcore, granarycore, paddockcore).** Kiro CLI 3.8.1 ends a
  turn after 300 model requests and does not let a user change the limit.
  These three runs reached it (Kiro's stop reason `max_turn_requests`), so
  they are unfinished. They are graded for function on the code they left
  (0.857, 0.786 and 0.733) and, like timeouts, are not judged.
- **No source change (cellarcore).** After two minutes Ergo wrote a file-write
  tool call as plain reply text instead of calling the tool; Kiro ended the
  turn and the run changed no source file. It scores 0 on function and has
  nothing to judge.

No run reached the flat 3-hour task bound; the longest, granarycore, took
53.8 minutes. The security scan (bandit) found no medium or high severity
issue in any judged run; freightcore's one low-severity finding scores it
0.95. Every run's integrity audit is clean (no web access, no benchmark-data
or answer-key paths; `integrity_audit` in runs.json).

## Credits instead of cost

Kiro meters Ergo in plan credits and reports no token counts, so no run has
`raw_tokens`, `token_usage` or `estimated_usd`: they are null, meaning
unavailable, not zero. Each run carries `kiro_credits`, from Kiro's usage
record for the run, and `model_requests`. Kiro marks Ergo Experimental and
meters it at 1.2 times its standard credit rate. The 23 scored runs used
1,637.3 credits (71.2 per task, 41.1 at the median); the discarded first
hedgecore attempt used another 75.5, reported beside the total and not in
it. Credits are plan units on the owner's Kiro Pro+ plan, not dollars.

## Judges

The scored panel is GPT-6.1 Sol (OpenAI) through Codex CLI 0.159.0 at medium
effort, in the seat and on the Codex pins it held under v3.27, and Grok 4.6
(xAI) through the Cursor CLI at medium effort, with the settings of the
published v3.24 record. Grok 4.6 ran through the Cursor CLI pinned to version
2026.10.01-e373342, with a digest of its version directory checked before
every stage; Cursor's shared launcher had since updated itself to
2026.11.22-e9042b2, which was not used. Neither lab is Amazon. Sessions are
fresh, tools disabled, workspace empty, model identity checked per call,
solver labels withheld. Protocol v3.35 changes nothing in the rubric,
controls, quirk keys, gates, repeats, seed or weights; both judges retook the
ten-program, five-repeat, twenty-gate calibration exam under v3.35 before
scoring any submission, and both passed all 20 gates without the one-gate
allowance.

The first round, v3.34, seated Muse Spark 1.3 and Grok 4.6. It stopped on
Muse's first calibration call, when Meta's API returned a billing error; no
call was counted and Grok had not started. The owner chose to seat GPT-6.1
Sol in Muse's place, and v3.35 changes nothing else (`earlier_round` in
judge-protocols.json).

Each judge made 142 counted calls (80 in calibration, 19 primary reviews, 5
repeats, 19 intent probes and 19 answer-key matches; with one judged cell
there are no pairwise checks), all of them selected. Each judge needed one
second attempt under the frozen single-retry rule. Grok's intent probe of
submission-008 returned malformed JSON and was valid on its second attempt.
GPT-6.1 Sol's answer-key match of submission-005 numbered the listed
departures from one instead of zero on both attempts ("Matched quirk must
cite a listed departure"); it was published through the frozen recovery
rule that renumbers a consistently one-based list, with the matches
themselves untouched (`operator_recoveries`). No call was marked invalid, no
submission is scored by one judge and no call stopped on a usage limit.
Cursor reports the display name "Grok 4.6 Medium" for the pinned model id
where the frozen settings say "Cursor Grok 4.6 Medium"; the wrapper accepts
the rename and records it on all 142 selected Grok calls. Neither judge
produced a reviewer fallback. Every attempt is archived beside its
replacement in the harness run directory.

## Population and run notes

- Kiro CLI 3.8.1, pinned by version with its self-update turned off, signed
  in to the owner's Kiro Pro+ plan, headless, with a custom agent limited to
  Kiro's file and shell tools (web, MCP and subagents excluded), inside the
  harness's macOS sandbox (harness `docs/DECISIONS.md`, 2026-12-01).
- One column at Kiro's default. Kiro offered five effort levels for Ergo on
  December 1 and 2, then stopped offering any for Ergo alone on December 2
  while still offering them for other models. Kiro never logged a level
  reaching the model, so the owner chose one column with no `--effort` flag.
  Every run's Kiro session records `amazon-ergo` as the served model and no
  effort level (`kiro_effort_recorded` is null for every run). The 23 Low runs
  and 5 Medium runs made before the withdrawal are unpublished evidence.
- Hedgecore ran twice. Its first attempt ended on one reply's output limit
  (Kiro's stop reason `max_tokens`) after 144 model requests, a stop the
  adapter does not grade, and the launcher reran the task with the owner's
  agreement (harness `docs/DECISIONS.md`, amendment of 2026-12-03). The rerun
  is the scored run; the first attempt is listed in `discarded_attempts` and
  not scored.
- The sweep ran from December 3, 2026, 17:11 UTC, to December 4, 03:49 UTC
  (December 3, 09:11 to 19:49, Pacific time), from the tag
  `bench/2026-12-03-amazon-ergo-frontier-v4-default`; every run's source block
  is clean and its task hash equals the frozen suite lock.
- Judging ran on December 6, 2026, from 15:32 to 17:43 UTC, in one window,
  from the tag `bench/2026-12-06-amazon-ergo-judging-v335`.
- One attempt per task; runs were not repeated, apart from hedgecore's
  ungraded first attempt.

## Withheld

Raw prompts and responses, submitted patches and reconstructed sources, the
quirk answer keys (they describe hidden-test behaviour), reviewer session
identifiers and usage receipts, solver event streams and Kiro session records,
and host binary paths.
