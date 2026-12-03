---
name: cs146s-week4-test-feature
description: Verify and implement a behavioral change in the CS146S Fall 2025 Week 4 FastAPI starter using targeted API regression tests and the full Week 4 suite.
---

Work in `week4/`, where the app resolves its frontend and SQLite paths. Take the requested behavior and any compatibility constraints as inputs.

1. Run the existing suite with `python -B -m pytest -q -p no:cacheprovider backend/tests`. Check setup and teardown errors separately from endpoint failures.
2. Add a focused regression in the existing test module. Use the `client` fixture with temporary SQLite, seed its data through the API, and assert exact results that could fail on the starter. Run the test module with the same command using its path in place of `backend/tests`.
3. Update the API and its existing frontend entry point as needed. Keep existing URLs and response shapes unless the change calls for a contract change.
4. Rerun the focused and full suites. For JavaScript edits, also run `node --check frontend/app.js`. Report the failing baseline and final results, including any environment blocker.

Use the existing Python and packages. Ask the user before installing dependencies. Keep endpoint tests isolated from the application's normal SQLite data.
