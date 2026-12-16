# VulcanBench Frontier v4: Muse Ember 1.1 under Code quality protocol v3.36

Public record for the December 2026 Muse Ember 1.1 report: 115 solver runs from
the December 10 to 13, 2026 Muse Code effort sweep (23 tasks, one attempt per
task at each of the five effort levels Low to Max, through Muse Code 1.4.28 on
a subscription sign-in in Standard mode), judged for Code quality by GPT-6.1
Sol and Grok 4.6 with Code quality at 33% of the combined score. Functional,
lint and complexity, and security measurements come from the sweep. Ember
passed 15, 13, 15, 15 and 18 of the 23 tasks from Low to Max. One run reached
the flat 3-hour task bound and is not judged; of the 114 finished runs, 113
carry a published Code quality score under v3.36, judged on December 14, and
one has none, for the reason below.

Muse Ember 1.1 (`muse-ember-1.1`) is Meta's smallest model, released on
December 8, 2026, and the second Meta model on the board after Muse Wonder
Full, whose record is in
[../swe-v4-musewonder-full-v326/](../swe-v4-musewonder-full-v326/). The
Frontier v4 board was archived on December 5, 2026, when the Frontier v5 board
launched; this sweep was run on request and joins the archived board without
changing any published column.

## Files

| File | What readers can inspect |
|---|---|
| [runs.json](runs.json) | Every run: task, effort, status (judged, unpublished or timeout), the four score factors, hidden behaviours fixed, each judge's reviewed score, human readability, maintainability and intent recovery, the combined score under the 33% and prior 20% profiles, the timeouts-as-0 figure and each judge's single-judge score, the judges that count for the run, the one-judge note, any operator recovery, integrity-audit verdicts, timing, model calls, raw tokens and token usage, API-equivalent cost, CLI version and binary hash, task hash, the model Muse Code reported, passed quirk families and evidence hash; the attempt set aside after the host slept is listed apart |
| [runs.csv](runs.csv) | The same 115 records flat for spreadsheets |
| [groups.json](groups.json) | Five effort aggregates with sample standard errors: per-judge means, pass counts, hidden behaviours fixed, runtime, cost, tokens, reasoning tokens and model calls |
| [calibration.json](calibration.json) | Each judge's calibration verdict under v3.36, every gate value, the allowance rule and control means |
| [judge-protocols.json](judge-protocols.json) | The exact system text, rubric, pair instruction, probe and match instructions, schemas, weights, repeats, seed, allowance rule, retry rule, control source hashes, the v3.36 population record, judge pins, the Cursor pin and display-rename record, counted calls, second attempts with their causes, the unpublished row, the one-judge row, the twelve recoveries, both quota stops and the three judging windows |
| [economics.json](economics.json) | API-equivalent cost and raw-token aggregates per effort, sweep totals, the rate table, sources and pricing limitations |
| [provenance.json](provenance.json) | Frozen source hashes, export checks and publication limits |
| [REPRODUCING.md](REPRODUCING.md) | Public arithmetic checks and links to the protocol documents, controls, runner and decision records |
| [Scores CSV](../swe-v4-muse-ember11-v336-scores.csv) | Aggregate values for spreadsheets |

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
figure, not the published score. `combined_timeouts_zero` is the judged
run's combined score, 0 for the run that timed out, and empty for the
unpublished run. `scored_panels` lists the judges that count for a run: both
for every judged run except Extra-high tallycore, which lists GPT-6.1 Sol
alone. Group means weight tasks equally. Standard errors are one sample
standard error across tasks. `hidden_behaviours` counts a task's fail-to-pass
hidden tests and `hidden_behaviours_fixed` the ones the run passed; the 23
tasks test 231 in all.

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

| Effort | Runs | Judged | Combined | SE | Timeouts as 0 | Code quality | Passed of 23 | Behaviours fixed of 231 | Min/task | $/task |
|---|---|---|---|---|---|---|---|---|---|---|
| low | 23 | 23 | 84.53 | 2.41 | 84.53 | 73.65 | 15 | 215 | 16.1 | 0.079 |
| medium | 23 | 22 | 81.55 | 3.20 | 78.00 | 73.65 | 13 | 199 | 22.9 | 0.084 |
| high | 23 | 23 | 85.59 | 1.25 | 85.59 | 70.93 | 15 | 216 | 19.9 | 0.093 |
| extra-high | 23 | 23 | 85.44 | 1.68 | 85.44 | 72.55 | 15 | 213 | 29.3 | 0.136 |
| max | 23 | 22 | 84.58 | 2.59 | 84.58 | 74.43 | 18 | 218 | 25.2 | 0.099 |

The scores do not rise with effort: High is best, Medium lowest, and Low,
High, Extra-high and Max sit within 1.06 points of each other, less than one
standard error of any of them. Reasoning does rise: the median run's
reasoning tokens go from 28.7K at low to 38.9K, 46.8K, 51.2K and 62.8K at
max, and the mean from 61.3K at low to 128.4K at extra-high (93.0K at max),
so the five levels are not one setting under five names. Eleven tasks are
solved at every level and three at none (cellarcore, paddockcore and
settlecore).

## The three rows that are not ordinary

- **Timeout (Medium lodgecore).** The run was still working at the flat
  3-hour task bound, so there is no finished submission and it is not judged.
  It counts as a failed task in every pass count, in time and in cost, and as
  0 in `combined_timeouts_zero`; with it as 0, Medium's combined score is
  78.00. It was the rerun of an attempt that the host's sleep broke (the
  laptop's lid was closed on December 11, 2 hours 35 minutes into the
  attempt). That attempt wrote no summary, is kept unscored and is listed in
  `discarded_attempts`.
- **Unpublished (Max codeccore).** Grok 4.6's intent probe has no valid
  response: one reply was not valid JSON, and the other carried a stray
  closing brace and quoted a line the code does not contain. No frozen rule
  covers that pair (`recover_trailing_braces` needs a stray brace on both
  attempts, and `invalidate_unrecoverable_probe` leaves a stray-brace reply
  alone), so the operator marked the call invalid by hand, on the precedent
  of v3.32, where the same codeccore line left two Gemini 4 Neon runs
  unpublished. The frozen summary publishes no Code quality score for a
  submission whose probe is invalid. No owner decision is recorded for this
  call: the owner was told on December 14 and can overrule, and the attempt
  files are untouched. The run passed its task and counts in tasks passed,
  minutes, tokens and cost. Max is therefore scored on 22 of 23 runs, and 113
  of the 114 runs eligible for judging are published (`unpublished` in
  judge-protocols.json).
- **One judge (Extra-high tallycore).** Grok 4.6's primary review quoted code
  the submission does not contain on both attempts. The frozen rule
  `invalidate_unrecoverable_primary` (owner precedent, 2026-09-23) marked it
  invalid, and the frozen summary scores the run's reviewed layer and intent
  recovery from GPT-6.1 Sol alone (`one_panel` in judge-protocols.json,
  `one_panel_note` in runs.json).

The security scan scores ten judged runs below 1: nine at 0.95 and Max
lodgecore at 0, which takes the Max security factor to 95.00. Five runs score
0 on function: the Medium timeout, and four that fixed 7 of their 9 hidden
behaviours but broke existing behaviour (matchcore at low and medium,
pacecore at medium and max). Every run's integrity audit is clean (no web
access, no benchmark-data or answer-key paths; the only paths outside the
workspace are Muse Code's own per-run session folder; `integrity_audit` in
runs.json).

## Cost and tokens

Each run carries `raw_tokens` (Muse Code's total including cache reads),
`token_usage` (input, cached input, output and reasoning tokens),
`model_calls` and `estimated_usd`. Prices are Meta's list rates for Muse
Ember 1.1 as the harness recorded them on 2026-12-10: $0.07 input, $0.002
cached input and $0.35 output per million tokens, one rate at any prompt
length, with cached input priced at the cache-read rate, solver inference
only. The runs used a Muse Code subscription sign-in (the High Usage plan),
so nothing was billed per token: the figure is what the same tokens would
cost on Meta's API at list price. Judging and the attempt set aside after the
host slept are excluded. The sweep stamped each run at those rates at run
time; the export recomputes every run's cost from its usage record and
refuses to write on any mismatch. All 115 runs are priced, the timeout
included; the sweep comes to $11.31, or about $0.10 per task, at about 17.9M
raw tokens per task, 97 to 98% of them cached input. `model_calls` and every token
figure are the main agent's. Muse Code 1.4.28 also made 134 goal-reminder
observer calls and 17 context-compaction calls of its own, which its session
log meters apart and the harness's usage record does not count: 18.4M input
and 0.10M output tokens over the sweep, which at the same list rates would add
$1.23 (11%). The saved session logs hold no record of the observer's own
sessions, so the model behind those calls is not recorded call by call. The
full traces at
https://github.com/morganlinton/vulcanbench-muse-ember11-traces show each one.

## Judges

The scored panel is GPT-6.1 Sol (OpenAI) through Codex CLI 0.159.0 at medium
effort, in the seat and on the Codex pins it held under v3.27, and Grok 4.6
(xAI) through the Cursor CLI at medium effort, with the settings of the
published v3.24 record: the pair that judged Amazon Ergo under v3.35, chosen
by the owner on December 13, 2026. Muse Spark 1.3, which judges most columns,
is a Meta model and cannot judge a Meta submission. Grok 4.6 ran through the
Cursor CLI pinned to version 2026.10.01-e373342, with a digest of its version
directory checked before every stage; Cursor's shared launcher had since
updated itself to 2026.12.04-3564be9, which was not used. Neither lab is
Meta. Sessions are fresh, tools disabled, workspace empty, model identity
checked per call, solver labels withheld. Protocol v3.36 changes nothing in
the rubric, controls, quirk keys, gates, repeats, seed or weights; both
judges retook the ten-program, five-repeat, twenty-gate calibration exam
under v3.36 before scoring any submission, and both passed all 20 gates
without the one-gate allowance.

GPT-6.1 Sol rates Ember's code above Grok 4.6 at every level, by 7.9, 8.6,
7.0, 4.6 and 6.0 points on the reviewed score from low to max (`by_panel` in
groups.json). Scored by Sol alone the combined scores would be 85.86, 82.97,
86.81, 86.32 and 85.44; by Grok alone 83.20, 80.13, 84.37, 85.29 and 83.73.

GPT-6.1 Sol made 437 counted calls (80 in calibration, 114 primary reviews, 5
repeats, 10 pairwise checks, 114 intent probes and 114 answer-key matches)
and Grok 4.6 made 436, with 113 matches, because no match follows the invalid
Max codeccore probe. Sol needed a second attempt on 18 calls under the frozen
single-retry rule (17 matches whose matched quirk cited a departure that is
not listed, one probe with an unsupported excerpt) and Grok on 9 (eight
unsupported excerpts, one JSON syntax error). Eleven of Sol's matches
numbered the departures from one instead of zero on both attempts and were
published through the frozen recovery rule that renumbers a consistently
one-based list, with the matches themselves untouched; one Grok review was
recovered by the frozen rule that re-wraps an excerpt to the source's line
breaks (`operator_recoveries`). Grok's other two failed pairs are the
tallycore review and the codeccore probe above. Cursor reports the display
name "Grok 4.6 Medium" for the pinned model id where the frozen settings say
"Cursor Grok 4.6 Medium"; the wrapper accepts the rename and recorded it 433
times. Neither judge produced a reviewer fallback. Every attempt is archived
beside its replacement in the harness run directory.

The round stopped twice and resumed on the same calls; no vote was discarded
(`quota_stops` and `judging_window_utc`). On December 14 at 06:50 UTC
(December 13, 22:50 PST) GPT-6.1 Sol's ChatGPT usage window ran out and Codex
returned 429 on one answer-key match. The frozen quota rule did not fire,
because the 429 is in Codex's event stream and not in the receipt's error
text, so at 13:58 UTC (05:58 PST) the operator archived the stopped attempt
by hand and the same call was rerun with identical inputs. The second stop
was the Max codeccore probe, at 20:06 UTC; the round resumed at 20:07 UTC and
the summary was written at 20:19 UTC. One Grok calibration call also met a
quota error and was rerun by the frozen quota rule after a 180-second wait.

## Comparisons on the report page and the cards

The two cards set Ember beside Claude Opus 5.5 and GPT-6.2 Sol, and beside
DeepSeek V4.1 Flash and GPT-6.1 Terra, the two published models nearest its
price. Every comparator figure is that model's published board row
([../swe-v4-board.csv](../swe-v4-board.csv)). Opus 5.5, GPT-6.2 Sol and
GPT-6.1 Terra were judged by Muse Spark 1.3 and Grok 4.6, and DeepSeek V4.1
Flash by Muse Spark 1.3 and GPT-6.1 Sol, so Ember shares one judge with each;
scores from different panels are not calibrated against each other. Each
model ran in its own lab's harness. DeepSeek V4.1 Flash was run at low, high
and max only.

## Population and run notes

- Muse Code 1.4.28 (`1.4.28-R10562.1`), pinned by the hash of its binary, on
  the owner's Muse Code subscription sign-in with Contributor mode off on
  every run (Standard mode), the skill-reminder plugin off as in the Muse
  Wonder Full runs, web tools off, inside the harness's macOS sandbox
  (harness `docs/DECISIONS.md`, 2026-12-10).
- Five effort levels, each sent explicitly; extra-high is Muse Code's
  `xhigh`. Muse Code reports the model it served, and every run reports
  `muse-ember-1.1` (`model_identity: provider-reported`).
- The sweep ran from December 11, 2026, 02:01 UTC, to December 14, 03:04 UTC
  (December 10, 18:01, to December 13, 19:04, Pacific time), from the tag
  `bench/2026-12-10-muse-ember11-frontier-v4`; every run's source block is
  clean and its task hash equals the frozen suite lock.
- The host slept from December 11, 07:25 PST, to December 12, 10:22 PST. The
  attempt in flight (Medium lodgecore) was set aside unscored and its task
  rerun from the same tag and protocol (harness `docs/DECISIONS.md`,
  2026-12-12). The 43 runs scored before the sleep were complete and are
  unaffected.
- The population froze on December 14, 2026, at 03:34 UTC (December 13,
  19:34 PST) with 114 rows, 1 excluded (the timeout) and none missing.
  Judging ran that day in three windows, from 03:34 to 20:19 UTC, from the
  tag `bench/2026-12-13-muse-ember11-judging-v336`; no sweep ran during or
  between them.
- One attempt per task and level; runs were not repeated, apart from the
  lodgecore attempt the host's sleep broke.

## Withheld

Raw prompts and responses, submitted patches and reconstructed sources, the
quirk answer keys (they describe hidden-test behaviour), reviewer session
identifiers and usage receipts, solver event streams and Muse Code session
records, and host binary paths.

That list is about this bundle. The solver's side of every run is published
separately, in full, at
https://github.com/morganlinton/vulcanbench-muse-ember11-traces: the task
prompt, every tool call with its input and output, the model's messages and
reasoning summaries, and every model call with its tokens and timing, with
host paths and names rewritten. The judges' prompts and responses are not
published.
