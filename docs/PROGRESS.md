# Rebuild handoff

**Current phase — FR-07 implemented locally on main.** FR-06 is committed as ce9ac91. FR-07 is uncommitted.

**Next step — Trace the Annual Reports link through watchlist_info(), CompanyService.get_section() and the Jinja template with Roger.**

## Current state

- No popup or manual entry. AKShare lookup is deferred. Info, Shareholders, Annual Reports, Research, Broker Interface and Notes are clickable placeholders.
- All 23 tests passed, including a monkeypatch test for the service-to-template flow. The earlier popup version remains in the Work in progress stash. Avoid applying it over FR-07.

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
