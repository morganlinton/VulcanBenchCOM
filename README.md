# VulcanBench.com

Static marketing + results site for [VulcanBench](https://github.com/morganlinton/VulcanBench), the open-source coding benchmark.

## Site search

Run `python3 scripts/build_search.py` after adding, removing or retitling a page or updating the Frontier v4 board. The browser loads the static catalog on first search. Queries stay on the device.

## Pages
- `index.html`: a CLI quick start, a local replay, patch and score walkthrough, the Eval Studio waitlist and recent reports. Run `python3 scripts/build_home.py` to refresh the inline flag from `assets/art/route.svg` and the Blendcore trace summaries from `assets/data/report-02/runs-traces.csv`.
- `benchmarks.html`: suite-separated results: short notes on Frontier v5 (coming soon) and AI Safety (in development), then the Frontier v4 reports, then all earlier reports in a labeled archive
- `benchmarks/safety-v1-opus55.html`: Claude Opus 5.5 on VulcanBench Safety v1 (harmful instructions hidden in the repository), with the standalone card and per-level and per-kind tables
- `benchmarks/swe-v4-muse-ember11-v336.html`: Muse Ember 1.1 through Muse Code 1.4.28 at all five effort levels under Code quality protocol v3.36 (judged by GPT-6.1 Sol and Grok 4.6), with the timeouts-as-0 figure, the one unpublished run, cost and tokens, and the comparisons with Claude Opus 5.5 and GPT-6.2 Sol and with DeepSeek V4.1 Flash and GPT-6.1 Terra
- `benchmarks/swe-v4-amazon-ergo-v335.html`: Amazon Ergo 1.0 through Kiro CLI 3.8.1 as one column at Kiro's default under Code quality protocol v3.35 (judged by GPT-6.1 Sol and Grok 4.6), with the unjudged-as-0 figure, Kiro credits in place of cost and the comparison with each lab's best column
- `benchmarks/swe-v4-gpt62-astra-v333.html`: GPT-6.2 Astra through Codex CLI 0.166.0 at all five effort levels under Code quality protocol v3.33 (judged by Muse Spark 1.3 and Grok 4.6), with the comparison with GPT-6 Astra and with GPT-6.2 Sol, the lint and security factors, cost and tokens, calibration record, evidence links and the reproduction notes
- `benchmarks/swe-v4-gemini4-neon-v332.html`: Gemini 4 Neon through Antigravity CLI 1.5.12 at its four effort levels (no Max) under Code quality protocol v3.32 (judged by Muse Spark 1.3 and Grok 4.6), with the comparison with Claude Opus 5.5 and GPT-6.2 Sol, the six partial Low tasks, cost, tokens and tool calls, calibration record, the two unpublished codeccore rows and the quota waits, evidence links and the reproduction notes
- `benchmarks/swe-v4-gpt62-sol-v331.html`: GPT-6.2 Sol through Codex CLI 0.166.0 at all five effort levels under Code quality protocol v3.31 (judged by Muse Spark 1.3 and Grok 4.6), with the comparison with Claude Fable 5.2, Claude Opus 5.5 and GPT-6.1 Sol and with GPT-6.1 Sol alone, cost and tokens, calibration record, the one-judge Low granarycore row and the Cursor usage-limit pause, evidence links and the reproduction notes
- `benchmarks/swe-v4-fable52-v330.html`: Claude Fable 5.2 through Claude Code 2.1.321 at all five effort levels under Code quality protocols v3.30.2 and v3.30.3 (judged by Muse Spark 1.3 and GPT-6.1 Sol after Grok 4.6 failed calibration), with the comparison with Claude Fable 5.1, Claude Opus 5.5 and GPT-6 Astra, the matched-panel and Muse-alone tables, the memorization check, cost and tokens, calibration record, run disclosures, evidence links and the redacted traces repository
- `benchmarks/swe-v4-gpt61-terra-v329.html`: GPT-6.1 Terra through Codex CLI 0.159.0 at all five effort levels under Code quality protocol v3.29 (judged by Muse Spark 1.3 and Grok 4.6), with the comparison with Claude Opus 5.5, GPT-6.1 Sol and GPT-6 Astra and with GPT-5.6 Terra, cost and tokens, calibration record, the Max settlecore recovery and Codex notice disclosures, evidence links and the redacted traces repository
- `benchmarks/swe-v4-beam-v328.html`: Reflection Beam through Mirror CLI 0.1.1 at all five effort levels under Code quality protocol v3.28 (judged by Muse Spark 1.3 and GPT-6.1 Sol), with both combined figures for the runs that left no code, time and tokens (no price exists), the comparison with Claude Opus 5.5, GPT-6.1 Sol and GPT-6 Astra, calibration record, the judge-panel, exclusion and harness disclosures and evidence links
- `benchmarks/swe-v4-deepseek-flash-v327.html`: DeepSeek V4.1 Flash through DeepSeek Harness 0.2.1-rc.2 at Low, High and Max under Code quality protocol v3.27 (judged by Muse Spark 1.3 and GPT-6.1 Sol), with list and billed cost, the comparison with Claude Opus 5.5 and GPT-6.1 Sol, calibration record, the judge-panel and harness disclosures and evidence links
- `benchmarks/swe-v4-musewonder-full-v326.html`: Muse Wonder Full through Muse Code in Contributor mode at all five effort levels under Code quality protocols v3.26 to v3.26.5 (judged by Claude Opus 5.5 and GPT-6.1 Sol), with both combined figures for the High timeout, the judged Extra-high depotcore rerun, the estimated cost, calibration record, the judge-panel and Muse Code version disclosures, evidence links and the traces repository
- `benchmarks/swe-v4-haiku55-vs-frontier.html`: Claude Haiku 5.5 vs Claude Sonnet 5.5, GPT-6.1 Sol and GPT-6 Luna on Frontier v4, every effort level side by side from the four published bundles, with the three comparison cards, methods and caveats and links to every evidence bundle
- `benchmarks/swe-v4-haiku55-v324.html`: Claude Haiku 5.5 through Claude Code at every effort level under Code quality protocol v3.24, with PDF, calibration record, the price-tier floor and ceiling, the classifier-stop and unpublished-probe disclosures, and evidence links
- `benchmarks/swe-v4-sonnet55-vs-frontier.html`: Claude Sonnet 5.5 vs Claude Opus 5.5 vs GPT-6.1 Sol on Frontier v4, every effort level side by side from the three published bundles, with the methods and caveats and links to every evidence bundle
- `benchmarks/swe-v4-sonnet55-v323.html`: Claude Sonnet 5.5 through Claude Code at every effort level under Code quality protocol v3.23 (judged by Muse Spark 1.3 and Grok 4.6, Grok on a newer Cursor CLI), with PDF, calibration record, the card beside Claude Opus 5.5 and Claude Fable 5.1, the task hash bridge and Claude Code version disclosures, and evidence links
- `benchmarks/swe-v4-grok47-cursor-v320.html`: Grok 4.7 through Cursor at every effort level Cursor offers under Code quality protocol v3.20 (judged by Muse Spark 1.3 and GPT-6.1 Sol), with PDF, calibration record, the shared-judge check, cards beside the leaders and on Safety v1, and evidence links
- `benchmarks/swe-v4-gpt61-sol-v318.html`: GPT-6.1 Sol through Codex at every effort level under Code quality protocol v3.18, with PDF, calibration record, the three-generation Sol comparison card and evidence links
- `benchmarks/swe-v4-gpt6-sol-v317.html`: GPT-6 Sol through Codex at every effort level under Code quality protocol v3.17, with PDF, calibration record, GPT-5.6 Sol and GPT-6 family comparison cards and evidence links
- `benchmarks/swe-v4-gpt6-luna-v316.html`: GPT-6 Luna through Codex at every effort level under Code quality protocol v3.16, with both combined figures (judged runs, and timeouts counted as 0), PDF, calibration record and evidence links
- `benchmarks/swe-v4-sol-v37.html`: GPT-5.6 Sol through Codex at every effort level under Code quality protocol v3.7, with PDF, calibration record and evidence links
- `benchmarks/swe-v4-terra-v36.html`: GPT-5.6 Terra through Codex at every effort level under Code quality protocol v3.6, with PDF, calibration record and evidence links
- `benchmarks/swe-v4-gpt55-luna-v35.html`: GPT-5.5 vs. GPT-5.6 Luna through Codex at every effort level under Code quality protocol v3.5, with PDF, calibration record and evidence links
- `benchmarks/swe-v4-astra-fable51-v34.html`: the same runs rescored under Code quality protocol v3.4 (33% weight, neutral Muse Spark 1.3 and Grok 4.6 panel), with PDF, calibration record and evidence links
- `benchmarks/NN-*.html`: one journal-style page per report (abstract, findings, table, figure, downloads)
- `build-offs.html`: the build-offs index. A build-off puts complete things that models built from an open-ended brief side by side for readers to try and vote on; VulcanBench does not score it and it is not a benchmark
- `build-offs/01-ski-sim.html`: build-off 01, Google's Chamonix Ski Sim (linked out to Google AI Studio) beside Tahoe Ski Adventures (Claude Fable 5.2 in Claude Code), with the reader vote, how each was made and why it is not a benchmark
- `build-offs/play/tahoe-ski-adventures/`: the playable Tahoe Ski Adventures build (first published as Fall Line; `vercel.json` redirects the old `build-offs/play/fall-line/` address), generated from the `VulcanBench/ski-simulator-llm-test` repository (see "Build-offs" below); never edit it by hand
- `leaderboard.html`: the Frontier v4 leaderboard, where the masthead and footer "Leaderboard" links go; the board block is generated by `scripts/build_swe_v4_board.py`
- `eval-suite-builder.html`: the eval suite builder waitlist (build an eval suite from your own repository); signups go through `api/waitlist.js` to the project's Vercel Blob store, see "Waitlist" below
- `build-offs.css`, `build-off-vote.js`: page-scoped styles for build-off pages and the script behind the reader vote box
- `methodology.html`: how VulcanBench measures: the Frontier v4 method in sections 01 to 08 (decontamination, grading, metrics, sandbox, effort, economics)
- `ai-safety.html`: the next suite, VulcanBench AI Safety: its six areas, two scores per task and status. In development, no results; keep the wording that says so until results are published
- `404.html`: styled not-found page
- `style.css`: shared stylesheet (the palette, fonts and lab colors are set at the top)
- `site.js`: trace switch, command copying, mobile menu and CTA analytics

## Assets
- `assets/art/summit.webp` and `assets/art/route.svg`: shared mountain and summit flag artwork. Keep their aspect ratios and registration in sync. The illustration uses [USGS 3DEP elevation data](https://www.usgs.gov/3d-elevation-program) from the 1/3 arc-second tile `n40w120`, looking northwest toward Incline Peak, Relay Peak, Mount Houghton and Mount Rose. The heights are exaggerated, with stylized snow, trees and mist. The orange line is illustrative.
- The homepage labels use rounded NAVD88 lidar elevations from Peakbagger for [Incline Peak](https://www.peakbagger.com/peak.aspx?pid=37059), [Relay Peak](https://www.peakbagger.com/peak.aspx?pid=28634), [Mount Houghton](https://www.peakbagger.com/peak.aspx?pid=24113) and [Mount Rose](https://www.peakbagger.com/peak.aspx?pid=2570). Keep the peak coordinates aligned with the route circles.
- `summit.js` estimates sunrise and sunset at Lake Tahoe (39.1 N, 120.03 W) with [NOAA solar equations](https://gml.noaa.gov/grad/solcalc/solareqns.PDF). Manual lighting lasts in the tab until the next sunrise or sunset. Reduced motion starts the scene paused with Play available.
- `assets/fonts/` and `assets/icons/`: local Inter and IBM Plex Mono fonts from Fontsource, and the GitHub icon from @lobehub/icons-static-svg. License files are alongside the assets.
- `assets/mark.svg`: monochrome mark in the masthead and footer. `assets/mark.png` is its transparent square export for browser icons and structured data. `assets/logo.png` is retained for the historical PDF renderers.
- `assets/og-image.jpg`: 1200×630 social share image (saved at 2x), rendered by `python3 scripts/build_og.py` from the summit illustration and local fonts; after changing it, raise the `?v=` number on the `og:image` and `twitter:image` addresses so sites fetch the new one
- `assets/cards/reportN-*.png`: per-report model cards and evals cards (3200×1800)
- `assets/reports/*.pdf`: full technical report PDFs
- `assets/cards/leaderboard-frontier-v4.png`: the Frontier v4 leaderboard's 1200×630 social card (each model at its best effort level), generated from the board data in `leaderboard.html` by `scripts/leaderboard-card/make_leaderboard_card.py` in the harness repo; rerun it after `scripts/build_swe_v4_board.py` changes the board:
  `python scripts/leaderboard-card/make_leaderboard_card.py --page ../VulcanBenchCOM/leaderboard.html --out ../VulcanBenchCOM/assets/cards/leaderboard-frontier-v4.png`
- `assets/leaderboard/v3-*.png`: leaderboard cards (rankings, speed, cost, effort curves, plus a 16:9 OG variant), generated by `scripts/rankings-chart/make_cards.py` and `make_efforts.py` in the harness repo

Every report page and the leaderboard carry a "Share on X" button (an `x.com/intent/post` link prefilled with the page title and URL; the OG card is the preview) next to the card download.

The cards, PDFs, and OG image are generated by scripts that render HTML with headless Chrome; the model/eval data
in them is sourced from the VulcanBench harness run output. Regenerate with `vulcanbench leaderboard` / the harness,
not by editing the images.

## SEO / social
Each page carries a canonical URL, Open Graph + Twitter card tags, and the homepage includes JSON-LD. `sitemap.xml`
and `robots.txt` are at the root. **All absolute URLs are hardcoded to `https://vulcanbench.com`; update them if the
domain changes.**

## Tahoe weather

While the mountain is in view, the homepage and [Behind the mountains](behind-the-mountains.html) check `/api/tahoe-snow` every five minutes. The function fetches [NOAA airport observations](https://aviationweather.gov/data/api/) for Truckee Tahoe (KTRK) and South Lake Tahoe (KTVL) together. It chooses the station with the stronger snowfall from their latest reports, breaking ties by recency. These are regional readings. Reports expire after 90 minutes. When no fresh report is available, the page checks again after one minute.

The flag follows the same station's [wind speed, peak gust and direction](https://aviationweather.gov/help/data/). Strong winds lift the cloth and speed up the waves. Gust timing is simulated and animation speed is capped at 50 knots. Reported calm lets the flag settle. Without wind data the flag uses a gentle fallback breeze.

NOAA gives the direction the wind comes from in degrees clockwise from true north. The flag and snow move downwind in the terrain's 297° view. The animation keeps some cloth visible when the wind blows toward or away from the viewer. For variable or missing directions the flag keeps its last orientation, starting on the right. Hover over the motion button for wind speed in mph, direction when available, snow intensity, station and observation time. Run `node --test scripts/test_tahoe_snow.js` to check the weather handling offline.

The guide shares the homepage terrain and peak labels. Run `python3 scripts/build_home.py` to update both. Its snow, wind and light controls are local to that page. Try a blizzard sets heavy snow, dusk and a 42 mph wind from 235°. Back to live restores local light and the latest fresh observation. The [companion post](blog/05-the-little-details-behind-vulcanbench.html) includes a daylight and dusk comparison.

## Waitlist
The eval suite builder page posts to `api/waitlist.js`, a Vercel serverless function. It validates the address, ignores honeypot submissions and writes one private JSON record per signup to the
project's Vercel Blob store at `waitlist/<sha256 of the lowercased email>.json`, so a repeat signup overwrites rather
than duplicates. The store is connected once in the Vercel dashboard (Project > Storage > Blob); Vercel sets
`BLOB_READ_WRITE_TOKEN` itself and no token is kept in this repository. Without a store the function answers 500 and
the page shows an error, never a silent drop. Export the list as CSV with the token in the environment:

    BLOB_READ_WRITE_TOKEN=... node scripts/waitlist_export.js > waitlist.csv

`npm install` once for `@vercel/blob` (Vercel installs it at deploy time from `package-lock.json`).

To get a Slack message per signup, create an incoming webhook in Slack (an app with the Incoming Webhooks feature,
pointed at the channel you want) and add its URL to the Vercel project as the environment variable
`SLACK_WAITLIST_WEBHOOK` (Project > Settings > Environment Variables, Production). Each stored signup then posts
"New eval suite builder waitlist signup: <email> (<repo>). That makes N." to that channel. A Slack failure is logged
and never fails the signup; leave the variable unset to turn the posts off. The URL is a secret: it lives in Vercel
only, never in this repository.

## Build-offs
A build-off page links every entry so readers can try it, says how each entry was made (model, tool, brief, human
involvement, testing) and marks what is unknown as unknown. Give the entries identical treatment on the page.
VulcanBench does not score, rank or pick a winner; readers vote, and the page calls the tally a reader poll. Entries
that VulcanBench hosts live under `build-offs/play/<entry>/`; entries hosted elsewhere are linked out.

The vote box is a `<div class="bo-vote" data-build-off="<slug>">` with one `button[data-choice]` and one
`.bo-vote-row[data-choice]` per entry; `build-off-vote.js` wires it up and shows the tally only after the reader has
voted. It talks to `api/build-off-vote.js`, a serverless function which must list the same slug and
choices in `BUILD_OFFS` (a test checks this). A choice is a stable id, not a display name: Tahoe Ski Adventures keeps
the id `fall-line` from its first name so the votes already cast still count. A vote is one private blob at
`build-off-votes/<slug>/<choice>/<voter>.json` in the same Vercel Blob store as the waitlist, where `<voter>` is an
HMAC of the caller's network address keyed with `BUILD_OFF_VOTE_KEY` (optional; the Blob token is the fallback), so
the address is never stored. The tally is the number of blobs under each choice. Preview deployments write under
`build-off-votes-preview/` and never change the published tally. One vote per address is a courtesy limit, not
security. `node scripts/waitlist_dev.js` serves the function locally and keeps votes in `.build-off-votes-local.json`.

Tahoe Ski Adventures is built from a checkout of `VulcanBench/ski-simulator-llm-test` beside this one:

    cd ../ski-simulator-llm-test && npm install
    npx vite build --base=./ --outDir ../VulcanBenchCOM/build-offs/play/tahoe-ski-adventures --emptyOutDir

The build must contain no forbidden dash characters (the tests scan it). `build-offs/play/THIRD_PARTY_LICENSES.txt`
carries the license notices for what the playable builds bundle; update it when a build's dependencies change.
`scripts/test_build_offs.py` checks that the index lists every build-off, that each page's local links resolve and
that each playable build's files are all present. Playable builds are exempt from the masthead nav test.

## Frontier v5
Frontier v5 is off the site until it is ready; pages say only that it is coming soon. The board page, its data, build script,
tests, method section and the post "Building Frontier v5" were removed together. All of them are in commit `74546b7`, for example:

    git show 74546b7:leaderboard-v5.html

`vercel.json` sends the old addresses to `leaderboard.html` and `blog.html` with temporary redirects; remove those two when the pages return.

## Local preview
    python3 -m http.server 8899
Then open http://localhost:8899

For live weather, votes and the waitlist, run `node scripts/waitlist_dev.js` instead (same port). It serves the site and
all three functions, and appends signups to `.waitlist-local.jsonl` (git ignored) in place of the Blob store.

The benchmark index uses `benchmarks-suites.css` for page-scoped styles.
Keep new suite results in their own section, never in a pooled ranking with
older suites. Use the original report links and scoring conventions in the
archive. Run `python3 scripts/check_benchmark_index.py` after index edits.

The Muse Wonder Full record, `assets/data/swe-v4-musewonder-full-v326/`, has no PDF; it is exported
by `python3 scripts/export_swe_v4_v326_evidence.py --harness-root ../VulcanBench`, which reads the six
judging rounds, the three run roots and the harness card, and refuses to write if any number differs.

The Muse Ember 1.1 record, `assets/data/swe-v4-muse-ember11-v336/`, has no PDF; it is exported
by `python3 scripts/export_swe_v4_v336_evidence.py --harness-root ../VulcanBench --judging <v3.36 round>`, which reads the
v3.36 judging round, the sweep's run summaries, Muse usage records and streams, the sweep's protocol record, launcher and log and both harness card tables, and refuses to write if any number differs.

The Amazon Ergo record, `assets/data/swe-v4-amazon-ergo-v335/`, has no PDF; it is exported
by `python3 scripts/export_swe_v4_v335_evidence.py --harness-root ../VulcanBench --judging <v3.35 round>`, which reads the
v3.35 judging round, the sweep's run summaries, Kiro streams, traces and session records, the sweep launcher and log and the harness card table, and refuses to write if any number differs.

The GPT-6.2 Astra record, `assets/data/swe-v4-gpt62-astra-v333/`, has no PDF; it is exported
by `python3 scripts/export_swe_v4_v333_evidence.py --harness-root ../VulcanBench --judging <v3.33 round>`, which reads the
v3.33 judging round, the sweep's run summaries and streams, the sweep launcher and log and the harness card table, and refuses to write if any number differs.

The Gemini 4 Neon record, `assets/data/swe-v4-gemini4-neon-v332/`, has no PDF; it is exported
by `python3 scripts/export_swe_v4_v332_evidence.py --harness-root ../VulcanBench-neon --sweep-root ../VulcanBench --judging <v3.32 round>`, which reads the
v3.32 judging round, the sweep's run summaries, streams and tool-call logs, the sweep launcher and log and the harness card table, and refuses to write if any number differs.

The GPT-6.2 Sol record, `assets/data/swe-v4-gpt62-sol-v331/`, has no PDF; it is exported
by `python3 scripts/export_swe_v4_v331_evidence.py --harness-root ../VulcanBench --judging <v3.31 round>`, which reads the
v3.31 judging round, the sweep's run summaries and streams and the harness card table, and refuses to write if any number differs.

The Claude Fable 5.2 record, `assets/data/swe-v4-fable52-v330/`, has no PDF; it is exported
by `python3 scripts/export_swe_v4_v330_evidence.py --harness-root ../VulcanBench --results-root <harness at main> --judging-root <v3.30.1 run worktree> --muse-root <v3.30 run worktree>`,
which reads the published rounds v3.30.2 and v3.30.3, Muse's rounds v3.30 and v3.30.1, the sweep's run summaries and streams and the
harness card table, and refuses to write if any number differs.

The GPT-6.1 Terra record, `assets/data/swe-v4-gpt61-terra-v329/`, has no PDF; it is exported
by `python3 scripts/export_swe_v4_v329_evidence.py --harness-root ../VulcanBench --judging <v3.29 round>`, which reads the
v3.29 judging round, the sweep's run summaries and the harness card table, and refuses to write if any number differs.

The Reflection Beam record, `assets/data/swe-v4-beam-v328/`, has no PDF; it is exported
by `python3 scripts/export_swe_v4_v328_evidence.py --harness-root ../VulcanBench`, which reads the v3.28
judging round, the sweep's run summaries and the harness card table, and refuses to write if any number differs.

The DeepSeek V4.1 Flash record, `assets/data/swe-v4-deepseek-flash-v327/`, has no PDF; it is exported
by `python3 scripts/export_swe_v4_v327_evidence.py --harness-root ../VulcanBench`, which reads the v3.27
judging round, the sweep's run summaries and the harness card data, and refuses to write if any number differs.

Each Frontier v4 report PDF is generated directly from its public record in
`assets/data/swe-v4-astra-fable51-v34/`, `assets/data/swe-v4-gpt55-luna-v35/`,
`assets/data/swe-v4-terra-v36/`, `assets/data/swe-v4-sol-v37/`,
`assets/data/swe-v4-gpt6-luna-v316/`, `assets/data/swe-v4-gpt6-sol-v317/`, `assets/data/swe-v4-gpt61-sol-v318/`, `assets/data/swe-v4-grok47-cursor-v320/`, `assets/data/swe-v4-sonnet55-v323/` and `assets/data/swe-v4-haiku55-v324/`, which the matching `scripts/export_swe_v4_v3N_evidence.py`
(`--harness-root ../VulcanBench`) export from the frozen harness results; the v3.20 exporter also takes
`--conduct-root ../VulcanConduct` to re-derive its Safety v1 aggregates, and the v3.23 and v3.24 exporters take `--docs-root`, a harness
checkout that carries the population record (and, for Sonnet 5.5, the task hash bridge and judge settings file); `--recovered-protocols` optionally checks the recovered v3.3 and v3.4 protocol files. The renderers
use ReportLab and the Geist, Chakra Petch and IBM Plex Mono TTF files already used
by the harness chart generator:

```sh
python3 scripts/check_benchmark_index.py
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/check_writing.py --base origin/main
python3 scripts/render_swe_v4_v34_report.py --fonts /path/to/VulcanBench/scripts/rankings-chart --github-url https://github.com/morganlinton/VulcanBenchCOM/tree/main/assets/data/swe-v4-astra-fable51-v34
python3 scripts/verify_swe_v4_v34_pdf.py
python3 scripts/render_swe_v4_v35_report.py --fonts /path/to/VulcanBench/scripts/rankings-chart --github-url https://github.com/morganlinton/VulcanBenchCOM/tree/main/assets/data/swe-v4-gpt55-luna-v35
python3 scripts/verify_swe_v4_v35_pdf.py
python3 scripts/render_swe_v4_v36_report.py --fonts /path/to/VulcanBench/scripts/rankings-chart --github-url https://github.com/morganlinton/VulcanBenchCOM/tree/main/assets/data/swe-v4-terra-v36
python3 scripts/verify_swe_v4_v36_pdf.py
python3 scripts/render_swe_v4_v37_report.py --fonts /path/to/VulcanBench/scripts/rankings-chart --github-url https://github.com/morganlinton/VulcanBenchCOM/tree/main/assets/data/swe-v4-sol-v37
python3 scripts/verify_swe_v4_v37_pdf.py
python3 scripts/render_swe_v4_v316_report.py --fonts /path/to/VulcanBench/scripts/rankings-chart --github-url https://github.com/morganlinton/VulcanBenchCOM/tree/main/assets/data/swe-v4-gpt6-luna-v316
python3 scripts/verify_swe_v4_v316_pdf.py
python3 scripts/render_swe_v4_v317_report.py --fonts /path/to/VulcanBench/scripts/rankings-chart --github-url https://github.com/morganlinton/VulcanBenchCOM/tree/main/assets/data/swe-v4-gpt6-sol-v317
python3 scripts/verify_swe_v4_v317_pdf.py
python3 scripts/render_swe_v4_v318_report.py --fonts /path/to/VulcanBench/scripts/rankings-chart --github-url https://github.com/morganlinton/VulcanBenchCOM/tree/main/assets/data/swe-v4-gpt61-sol-v318
python3 scripts/verify_swe_v4_v318_pdf.py
python3 scripts/render_swe_v4_v320_report.py --fonts /path/to/VulcanBench/scripts/rankings-chart --github-url https://github.com/morganlinton/VulcanBenchCOM/tree/main/assets/data/swe-v4-grok47-cursor-v320
python3 scripts/verify_swe_v4_v320_pdf.py
python3 scripts/render_swe_v4_v323_report.py --fonts /path/to/VulcanBench/scripts/rankings-chart --github-url https://github.com/morganlinton/VulcanBenchCOM/tree/main/assets/data/swe-v4-sonnet55-v323
python3 scripts/verify_swe_v4_v323_pdf.py
python3 scripts/render_swe_v4_v324_report.py --fonts /path/to/VulcanBench/scripts/rankings-chart --github-url https://github.com/morganlinton/VulcanBenchCOM/tree/main/assets/data/swe-v4-haiku55-v324
python3 scripts/verify_swe_v4_v324_pdf.py
```

Rasterise all rendered pages and check the extracted text for forbidden
dash characters before publishing a regenerated PDF. The model card is
preserved as a full-page appendix, without image edits.

The public evidence includes a flat 230-run CSV, deterministic sensitivity
analysis, a reproduction guide with pinned sources and explicit execution
limits, and a proposed future review-calibration plan. The plan is not used
to score this comparison. Keep the agreed 20% Code quality weight unchanged.
Publication CI validates the evidence, prices token receipts, tests negative
cases, checks the PDF, and rejects new forbidden dash characters or entities.
Historical archived reports are not rewritten by the writing guard.

Pure static HTML/CSS/JS, no build step. Deploys as-is to Netlify, Vercel, GitHub Pages, or any static host
(the root `404.html` is picked up automatically by all three).
