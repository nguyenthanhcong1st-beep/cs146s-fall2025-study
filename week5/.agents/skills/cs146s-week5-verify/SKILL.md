---
name: cs146s-week5-verify
description: Run the CS146S Week 5 Notes and Action Items API checks before and after integrating changes, with temporary SQLite databases and a report of any regressions.
---

Take a task area as input: Notes, Action Items, or both. Run from the `week5/` directory because the starter resolves the frontend relative to it.

- For Notes, run `python -B -m pytest -q -p no:cacheprovider backend/tests/test_notes.py`. Check that edited data persists and that a rejected edit leaves the stored note intact.
- For Action Items, run the same command with `backend/tests/test_action_items.py`. Check open and completed filtering, a successful bulk request, and that an invalid bulk request leaves the whole batch unchanged.
- Rerun with `backend/tests` after integration. For frontend edits, run `node --check frontend/app.js` and `node --test frontend/tests/app.test.cjs`.
- Report commands, pass/fail results, and any test you could not run. Keep API requests on the fixture database. Use the existing Python environment described in the Week 5 README and get user approval before installing anything.
