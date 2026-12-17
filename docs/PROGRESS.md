# Rebuild handoff

**Current phase — FR-01 implemented.** The homepage reads 2026 Q2 from a single configured file. All three pytest cases passed.

**Next step — Discuss year and quarter selection.**

## Milestones

- 2026-12-16 — Reviewed original app, established handoff, drafted requirements and implemented the confirmed single-quarter view.

- Configured pytest to include the project root in its import path. Both pytest and python -m pytest passed all three tests.

- 2026-12-17 — Converted homepage tests to pytest with tmp_path and monkeypatch. All three passed. Use `uv run pytest`.
