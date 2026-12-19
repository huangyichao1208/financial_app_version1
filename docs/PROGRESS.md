# Rebuild handoff

**Current phase — FR-05 implemented locally.** FR-04 is committed as 3a17d04. Watchlist changes remain uncommitted.

**Next step — Review FR-05 with Roger.** Trace add_to_watchlist() through get_watchlist_repository(), __init__ and save_stock(). Discuss research notes as a possible FR-06.

## Current state

- Run `uv run app.py` in financial_app_version1. Preserve Roger's multiline CSS.
- Four categories use a new local watchlists.sqlite3. No original memberships were imported. Lookup covers quarterly JSON files plus manual entry. Watchlist rows currently display name, code and Remove.
- All 17 tests passed after the repository refactor. Flask test client verified adding and removing 002648 across all four categories using real quarterly data and a temporary database. Browser layout remains unchecked.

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
