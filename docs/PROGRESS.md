# Rebuild handoff

**Current phase — FR-02 implemented.** The homepage supports year and quarter selection. Default remains 2026 Q2.

**Next step — Walk through the GET form and request.args with Roger.** User-controlled sorting is a possible FR-03, pending discussion.

## Current state

- Run `uv run app.py` in financial_app_version1. All eight original JSON files are available locally.
- Six pytest cases passed. Flask test client verified HTTP 200 and matching row counts for all eight periods. Browser appearance has not been checked.
- FR-01 was reconstructed, tested and pushed to main as 2ceaa5d. FR-02 remains uncommitted. Preserve the existing study notes and test comments.

## Milestones

- 2026-12-16 — Reviewed original app, established handoff, drafted requirements and implemented the confirmed single-quarter view.

- Configured pytest to include the project root in its import path. Both pytest and python -m pytest passed all three tests.

- 2026-12-17 — Converted homepage tests to pytest with tmp_path and monkeypatch. All three passed. Use `uv run pytest`.
- 2026-12-17 — Added FR-02 period selection using a GET form and validated query parameters.
