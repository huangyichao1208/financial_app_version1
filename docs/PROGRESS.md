# Rebuild handoff

**Current phase — FR-06 implemented locally.** FR-05 is committed as 088345b. FR-06 remains uncommitted.

**Next step — Review the homepage navigation with Roger.** Follow his next feature request.

## Current state

- Run `uv run app.py`. The homepage opens Information Gap. The upper-right link opens /gap-stocks.
- All 20 tests passed. Flask client verified the homepage → gap stocks → company → filtered list → homepage flow with 2025 Q3 ascending. Browser layout has not been checked.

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
