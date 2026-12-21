# Rebuild handoff

**Current phase — FR-11 implemented locally and uncommitted.** FR-10 is committed as 55636f4.

**Next step — Review the FR-11 diff before committing, including the new static/gap_stocks.js file.**

## FR-11 — 2026-12-21

1. Create watchlists on the homepage without editing `constants.py`.
2. Click a company in Gap Stocks to choose a watchlist or cancel.
3. Delete any default or custom watchlist after confirmation.
4. The `WatchlistRepository` class now manages categories in SQLite.

## Current state

- 49 offline tests passed with two py_mini_racer deprecation warnings. JavaScript syntax and git diff checks passed. Browser verification with temporary SQLite created 科技 / AI, canceled one selection and saved 鼎捷数智 (300378) to the new list. Automated tests cover deletion, recreating a list with the same name and the empty state. No known FR-11 blockers.
- The earlier FR-10 browser check of refresh controls remains outstanding. Automated tests cover that flow.
- AKShare 1.20.82 is installed and locked. External matching accepts six-digit codes only. Info caches five fields by stock code with manual Refresh, while the other sections remain previews.
- FR-10 uses one section refresh route. Only Info fetches data. Four previews show an unavailable message and Notes has no refresh action.
- FR-09 live Flask checks on a temporary database added 600030 and 000066 and verified five populated fields for each.
- An earlier Work in progress stash contains the old popup version. Leave it untouched.

## Milestones

- 2026-12-16 — Reviewed original app, established handoff, drafted requirements and implemented the confirmed single-quarter view.

- Configured pytest to include the project root in its import path. Both pytest and python -m pytest passed all three tests.

- 2026-12-17 — Converted homepage tests to pytest with tmp_path and monkeypatch. All three passed. Use `uv run pytest`.
- 2026-12-17 — Added FR-02 period selection using a GET form and validated query parameters.
- 2026-12-17 — Added FR-03 gap gain sorting with newest announcements first for ties.
- 2026-12-18 — Implemented FR-04 quarterly company details and return navigation.
- 2026-12-18 — Added FR-05 categorized watchlists with SQLite persistence and isolated tests.
- 2026-12-18 — Changed watchlist labels and search placeholder to English. Company names and category IDs remain unchanged.
- 2026-12-19 — Extracted WatchlistRepository without changing the schema or routes. Added a standalone update and persistence test.
- 2026-12-19 — FR-06 moved watchlists to the homepage and removed the redirect for old quarterly URLs.
- 2026-12-19 — Aligned index.html with My Watchlists and gap_stocks.html with quarterly research. Updated navigation, tests and study examples.
- 2026-12-19 — FR-07 added inline feedback for unmatched stocks and watchlist company previews.
- 2026-12-19 — Moved the six placeholder messages into CompanyService methods. External integrations remain deferred.
- 2026-12-20 — FR-07 split CSS into base.css and four page stylesheets. All 23 tests passed. Flask checks verified stylesheet order and CSS responses on all four pages. Browser appearance has not been checked after the split.
- 2026-12-20 — FR-08 replaced watchlists.py with StockMatch, grouped quarter, watchlist and company section labels in constants.py and added the AKShareClient stub.
- 2026-12-20 — FR-09 enabled CNInfo and THS lookups and the five-field Company Info panel.
- 2026-12-20 — Updated Company Info to a pale green panel with white cards and dark green labels.
- 2026-12-20 — FR-09 added CompanyProfileRepository and manual Refresh. Temporary SQLite test for 600030 measured 3749 ms on first load and 1 ms on cached GET with both network methods blocked.
- 2026-12-20 — FR-09 documentation now maps class and function relationships in a table and groups requirements into Added and Changed lists. Follow this format for future features.
- 2026-12-20 — FR-09 introduced GapStockRepository and renamed the finder and profile repository to StockFinder and CompanyProfileRepository. Verified all eight quarterly files, 400 records and both sort directions for each list.

- 2026-12-20 — Implemented FR-10 shared section refresh with category and section preserved after redirect.
