# Rebuild handoff

**Current phase — FR-08 implemented locally.** FR-07 was committed as 355c5ba. FR-08 is uncommitted.

**Next step — Review how add_to_watchlist() injects the client into StockMatch and how tests replace it.**

## Current state

- Local JSON matching works. AKShareClient.find_stock() is a placeholder. No AKShare installation or live requests.
- All 26 tests passed, including local priority, fallback and saving an injected result. Leave the earlier Work in progress stash untouched.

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
