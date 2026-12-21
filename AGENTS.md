# Continuing the rebuild

At the start of each chat in this repository, read `docs/PROGRESS.md` first. Check `git status --short` and `git log -3 --oneline` against the handoff. Review relevant changes, including uncommitted work, before continuing. Preserve the user's edits. If the handoff is stale, reconcile it with the files and explain any uncertainty.

- Work in `financial_app_version1`. The sibling `financial-data-platform` is a reference for existing behavior. Keep its code and database untouched during the rebuild.
- Follow the user's current request. When asked to continue, start with the next step in the handoff. Work in small, verifiable steps.
- Record agreed behavior and acceptance criteria in `docs/REQUIREMENTS.md` and design decisions with reasons in `docs/ARCHITECTURE.md`. Distinguish proposals from decisions. Treat Roger's study notes, including everything under `studynotes/`, as read-only unless he explicitly asks to edit them.
- From FR-09 onward, group each feature's requirements into short Added and Changed lists, omitting empty groups. In the architecture document, use a table to show the flow, Python files, functions or methods, class relationships and responsibilities.
- Before finishing a session that changes project state or decisions, refresh `docs/PROGRESS.md`. Keep one current phase and one concrete next step at the top. Record completed work, checks and results, outstanding questions or blockers, and any relevant uncommitted work. Append a short dated milestone when appropriate. Never mark planned work as completed.
