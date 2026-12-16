# Public data files

`swe-v4-astra-fable51-v34/` is the public record of the September 9, 2026
Astra and Fable 5.1 comparison under Code quality protocol v3.4. It is exported
from the frozen harness results by `scripts/export_swe_v4_v34_evidence.py`,
which recomputes every row and refuses to write on any mismatch. The folder's
README lists each file. `swe-v4-astra-fable51-v34-scores.csv` holds the ten
model/effort aggregates for spreadsheets.

`swe-v4-sol-v37/` is the public record of the September 19, 2026 GPT-5.6 Sol
report under Code quality protocol v3.7, exported by
`scripts/export_swe_v4_v37_evidence.py` on the same terms; its README explains
the one Max run without a published Code quality score.
`swe-v4-sol-v37-scores.csv` holds its five effort aggregates.

`swe-v4-gpt6-luna-v316/` is the public record of the September 28, 2026 GPT-6
Luna report under Code quality protocol v3.16, exported by
`scripts/export_swe_v4_v316_evidence.py` on the same terms; its README explains
the six runs stopped at the 3-hour bound and the two combined figures.
`swe-v4-gpt6-luna-v316-scores.csv` holds its five effort aggregates.

`swe-v4-gpt6-sol-v317/` is the public record of the September 30, 2026 GPT-6
Sol report under Code quality protocol v3.17, exported by
`scripts/export_swe_v4_v317_evidence.py` on the same terms; its README explains
the one Medium run without a published Code quality score and the one
formatting-only recovery of a judge review.
`swe-v4-gpt6-sol-v317-scores.csv` holds its five effort aggregates.

`swe-v4-gpt61-sol-v318/` is the public record of the October 1, 2026 GPT-6.1
Sol report under Code quality protocol v3.18, exported by
`scripts/export_swe_v4_v318_evidence.py` on the same terms; its README explains
the one Medium run scored from Muse Spark 1.3 alone, the one escaping recovery
of a judge probe and the three evidence rebuilds.
`swe-v4-gpt61-sol-v318-scores.csv` holds its five effort aggregates.

`swe-v4-grok47-cursor-v320/` is the public record of the October 4, 2026
Grok 4.7 report under Code quality protocol v3.20, exported by
`scripts/export_swe_v4_v320_evidence.py`; its README explains the different
judge pair (Muse Spark 1.3 and GPT-6.1 Sol), the shared-judge check, the one
Medium timeout, why there is no cost, and the Safety v1 aggregates.
`swe-v4-grok47-cursor-v320-scores.csv` holds its four effort aggregates.

`swe-v4-sonnet55-v323/` is the public record of the October 8, 2026
Claude Sonnet 5.5 report under Code quality protocol v3.23, exported by
`scripts/export_swe_v4_v323_evidence.py`; its README explains the sweep that
predates the tagged-worktree rule and the task hash bridge that admitted it,
the judge settings and Cursor version, the Claude Code version mix, and why cost is Claude
Code's own reported total.
`swe-v4-sonnet55-v323-scores.csv` holds its five effort aggregates.

`swe-v4-haiku55-v324/` is the public record of the October 12, 2026 Claude
Haiku 5.5 report under Code quality protocol v3.24, exported by
`scripts/export_swe_v4_v324_evidence.py`; its README explains the three
classifier-stop exclusions, the unpublished max codeccore probe, the price-tier
floor and ceiling, the two pauses and the judge settings.
`swe-v4-haiku55-v324-scores.csv` holds its five effort aggregates.

`swe-v4-musewonder-full-v326/` is the public record of the October 17, 2026
Muse Wonder Full report under Code quality protocols v3.26 to v3.26.3, with
Max (v3.26.5) and the Extra-high depotcore rerun (v3.26.4) added on November
4, 2026, exported by `scripts/export_swe_v4_v326_evidence.py`; its README explains the
judge panel (Claude Opus 5.5 and GPT-6.1 Sol, and why), the two Muse Code
versions, the timeout and both combined figures, the depotcore rerun, and the estimated cost.
`swe-v4-musewonder-full-v326-scores.csv` holds its five effort aggregates.

`swe-v4-deepseek-flash-v327/` is the public record of the October 23, 2026
DeepSeek V4.1 Flash report under Code quality protocol v3.27, exported by
`scripts/export_swe_v4_v327_evidence.py`; its README explains the judge panel
(Muse Spark 1.3 and GPT-6.1 Sol, and why), DeepSeek Harness and its settings,
the two pauses, and list-price and billed cost.
`swe-v4-deepseek-flash-v327-scores.csv` holds its three effort aggregates.

`swe-v4-gpt62-sol-v331/` is the public record of the November 19, 2026
GPT-6.2 Sol report under Code quality protocol v3.31, exported by
`scripts/export_swe_v4_v331_evidence.py`; its README explains the judge panel
(Muse Spark 1.3 and Grok 4.6), the Codex settings, the one-judge row, the
Cursor usage-limit pause and list-price cost. `swe-v4-gpt62-sol-v331-scores.csv`
holds its five effort aggregates.

`swe-v4-muse-ember11-v336/` is the public record of the December 15, 2026
Muse Ember 1.1 report under Code quality protocol v3.36, exported by
`scripts/export_swe_v4_v336_evidence.py`; its README explains the judge panel
(GPT-6.1 Sol and Grok 4.6, because Muse Spark 1.3 cannot judge a Meta model),
the Muse Code settings, the Medium timeout, the unpublished Max run, the
one-judge row, the two judging stops and API-equivalent cost.
`swe-v4-muse-ember11-v336-scores.csv` holds its five effort aggregates.

`swe-v4-amazon-ergo-v335/` is the public record of the December 9, 2026
Amazon Ergo report under Code quality protocol v3.35, exported by
`scripts/export_swe_v4_v335_evidence.py`; its README explains the judge panel
(GPT-6.1 Sol and Grok 4.6, after the stopped v3.34 round), the Kiro settings,
the four unjudged runs, the hedgecore rerun and Kiro credits in place of cost.
`swe-v4-amazon-ergo-v335-scores.csv` holds its one aggregate.

`swe-v4-gpt62-astra-v333/` is the public record of the November 24, 2026
GPT-6.2 Astra report under Code quality protocol v3.33, exported by
`scripts/export_swe_v4_v333_evidence.py`; its README explains the judge panel
(Muse Spark 1.3 and Grok 4.6), the Codex settings, the security scan's
low-severity findings and list-price cost.
`swe-v4-gpt62-astra-v333-scores.csv` holds its five effort aggregates.

`swe-v4-gemini4-neon-v332/` is the public record of the November 21, 2026
Gemini 4 Neon report under Code quality protocol v3.32, exported by
`scripts/export_swe_v4_v332_evidence.py`; its README explains the judge panel
(Muse Spark 1.3 and Grok 4.6), the Antigravity settings and custom agent, the
two unpublished codeccore rows, the quota waits and list-price cost.
`swe-v4-gemini4-neon-v332-scores.csv` holds its four effort aggregates.

`swe-v4-fable52-v330/` is the public record of the November 13, 2026
Claude Fable 5.2 report under Code quality protocols v3.30.2 and v3.30.3,
exported by `scripts/export_swe_v4_v330_evidence.py`; its README explains the
judge panel (Muse Spark 1.3 and GPT-6.1 Sol, after Grok 4.6 failed
calibration), the Claude Code settings, the two-receipt runs, the recoveries
and list-price cost. `swe-v4-fable52-v330-scores.csv` holds its five effort
aggregates.

`swe-v4-gpt61-terra-v329/` is the public record of the October 30, 2026
GPT-6.1 Terra report under Code quality protocol v3.29, exported by
`scripts/export_swe_v4_v329_evidence.py`; its README explains the judge panel
(Muse Spark 1.3 and Grok 4.6), the Codex settings, the Max settlecore
recovery, the Codex model metadata notice and API-equivalent cost.
`swe-v4-gpt61-terra-v329-scores.csv` holds its five effort aggregates.

`swe-v4-beam-v328/` is the public record of the October 27, 2026 Reflection
Beam report under Code quality protocol v3.28, exported by
`scripts/export_swe_v4_v328_evidence.py`; its README explains the judge panel
(Muse Spark 1.3 and GPT-6.1 Sol, and why), Mirror CLI and its settings, which
runs are judged and why, both combined figures, and why there is no cost.
`swe-v4-beam-v328-scores.csv` holds its five effort aggregates.

Earlier suite results live in their own report pages and keep their original
scoring conventions; do not pool them with Frontier v4.

`report-01/` holds the derived numbers behind Report 01, "How Claude Fable 5.2
thinks" (November 12, 2026): `summary.json` (every figure on the page),
`runs-traces.csv` (one row per Claude Code run of Fable 5.2 and Opus 5.5, Opus
5.5 runs with refusal fallback left out) and `runs-records.csv` (receipts and
patch shape for every run of Fable 5.2, Fable 5.1, Opus 5.5 and GPT-6 Astra).
`scripts/build_report01_data.py` builds them from the private run records and
`scripts/build_report01_charts.py` draws the page's charts from `summary.json`.
No file contains thinking text or task content.
