# Week 5 parallel development

This playbook is the Codex counterpart to the Week 5 exercise with agents in separate Warp tabs. Inputs are two independent tasks, their endpoint contracts, and exclusive file ownership. Outputs are two reviewed feature changes, a combined UI, and a test report.

1. The coordinator checks the worktree for prior user edits, fixes shared test setup, and defines request and response contracts.
2. Launch two Codex subagents concurrently. Give each the relevant task, its owned router and tests, and the existing Week 5 verification skill. Both agents may read shared files. The coordinator owns shared schemas, the frontend, and the test harness.
3. Each agent reports its files, targeted test results, and compatibility concerns. Resolve changes that cross ownership with the coordinator before editing shared files.
4. The coordinator reviews both implementations and runs the full test suite after joining the changes. Exercise the combined UI and the API error paths against disposable test data. Record unresolved failures in the write-up.

## Week 5 run

| Role | Scope | Contract |
| --- | --- | --- |
| Notes agent | `backend/app/routers/notes.py`, `backend/tests/test_notes.py` | `PUT /notes/{id}` accepts title and content, returns the updated note. `DELETE /notes/{id}` returns 204. Missing IDs return 404. |
| Action Items agent | `backend/app/routers/action_items.py`, `backend/tests/test_action_items.py` | Optional `completed` filter. Bulk POST accepts `{"ids":[1,2]}`, returns updated items, and returns 404 with the whole batch rolled back if any ID is missing. |
| Coordinator | Shared schemas, frontend, workflow, documentation, verification | Keep the existing list, create, and single-item routes usable. Verify UI recovery from failures. |

Keep development local. The role assignments describe write scope for the exercise. Use isolated SQLite databases for tests.
