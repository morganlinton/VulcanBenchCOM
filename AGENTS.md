# VulcanBench site writing rules

Use plain hyphens, commas, colons or separate sentences. Never introduce em
dash or en dash characters (U+2014 or U+2013), including HTML entities for
those characters, in page copy, code, comments, reports or commit messages.
Keep headings plain. Preserve historical measurements and scoring caveats.

Run `python3 scripts/check_benchmark_index.py` for benchmark index changes.
Run `python3 scripts/build_sitemap.py` after adding or editing pages; CI checks it is current.
Run `python3 -m unittest discover -s scripts -p 'test_*.py'` for regression tests,
including the Frontier v4 bundle and report page checks.
Run the matching `python3 scripts/verify_swe_v4_v3N_pdf.py` (needs pypdf) after regenerating a PDF.
Run `python3 scripts/build_swe_v4_board.py --check` after touching any Frontier v4 bundle; the leaderboard block is generated from them.
Run `python3 scripts/build_home.py` after the Frontier v4 board changes; the steel V and the cost rods on the home page are generated from assets/data/swe-v4-board.json, and CI checks they are current.
The site is dark and nearly colorless; color means something was measured or heated. The palette in style.css is the one steel takes on as it is tempered (straw, bronze, purple, violet, blue, pale blue): `data-hue` on `<body>` picks a page's stage and its close-up picture, and `lab-*` classes are the lab colors, lifted to read on black. A suite without results is drawn as an outline, never as colored steel. The logo stays black and white.
`forge.js` draws the live steel V. Run `python3 scripts/build_steel.py` after changing it or the Frontier v4 board (needs Google Chrome with a GPU, and cwebp); CI checks that the still pictures are current.
Frontier v5 is off the site until it is ready; say only that it is coming soon. README.md says how to bring its pages back.
Run `python3 scripts/build_og.py` after the Frontier v4 board, forge.js or the sharing image design changes (needs Google Chrome); CI checks that `assets/og-image.jpg` is current.
Run `python3 scripts/check_writing.py --base origin/main` before committing.
Keep the current preview PR unmerged until the user approves a merge.
