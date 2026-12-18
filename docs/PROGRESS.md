# Rebuild handoff

**Current phase — FR-03 implemented locally.** Review the Gap gain dropdown and stable sorting with Roger before committing.

**Next step — Try 2025 Q3 with Lowest first and compare with Highest first.** Company details are a possible FR-04, pending discussion.

## Current state

- Run `uv run app.py` in financial_app_version1. FR-02 is committed as 8cf9862. FR-03 remains uncommitted.
- Nine pytest cases passed. Flask client checks verified the stock order for all eight files in both directions. Browser appearance has not been checked.

## Milestones

- 2026-12-16 — Reviewed original app, established handoff, drafted requirements and implemented the confirmed single-quarter view.

- Configured pytest to include the project root in its import path. Both pytest and python -m pytest passed all three tests.

- 2026-12-17 — Converted homepage tests to pytest with tmp_path and monkeypatch. All three passed. Use `uv run pytest`.
- 2026-12-17 — Added FR-02 period selection using a GET form and validated query parameters.
- 2026-12-17 — Added FR-03 gap gain sorting with newest announcements first for ties.
