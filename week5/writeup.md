# Week 5 Write-up

## Submission details

| Field | Entry |
| --- | --- |
| Name | Nguyễn Thành Công |
| SUNet ID | Self-study copy. Add your ID if submitting for grading. |
| Time spent | Student time was not recorded. |
| Tooling | Local Codex self-study version with a saved skill and two concurrent Codex subagents. |
| References | [Week 5 assignment](assignment.md), [Warp Drive](https://docs.warp.dev/knowledge-and-collaboration/warp-drive/), [Codex skills](https://learn.chatgpt.com/docs/build-skills) |

## Tasks and autonomy

| Task | Difficulty | Autonomy and supervision |
| --- | --- | --- |
| #3 Full Notes CRUD with optimistic UI | Medium | The Notes agent could modify its router and backend tests and run targeted checks. The coordinator owned shared validation, implemented the Notes UI, and verified success and rollback before running the integrated suite. |
| #4 Action item filters and bulk complete | Medium | The Action Items agent could modify its router and backend tests and run targeted checks. The coordinator owned the request schema and UI. The coordinator reviewed the database transaction and verified that a missing ID left the whole batch unchanged. |

The file ownership was enforced through task instructions and reviewed diffs. Agents used local test commands against isolated SQLite fixtures. The workflow stayed in the local project.

## Automation A — Saved verification prompt

**Design.** The repository-scoped Codex skill takes Notes, Action Items, or both as input. It chooses the targeted pytest module, tests isolated API behavior, reruns the full suite after integration, and runs the frontend checks when JavaScript changes. Its output is the commands, results, and any environmental blocker. Start Codex in `week5/` and use `$cs146s-week5-verify` with the desired task. [Verification skill](.agents/skills/cs146s-week5-verify/SKILL.md) · [Windows commands](README.md#test)

**Before and after.** The starter used one general suite and its SQLite connection pool could leave temporary files locked on Windows. The shared fixture now creates a temporary database per endpoint test and disposes it after use. The saved prompt guides both agents through the same targeted checks before the coordinator runs the combined suite.

**How it was used.** The new Notes API tests initially reported one pass and seven failures against the starter. The new Action Items tests initially reported one pass and four failures. After implementation, the focused suites passed eight Notes and five Action Items tests. The integrated run passed all 14 backend tests, including the starter extraction test, plus two frontend tests covering optimistic rollback and bulk completion.

## Automation B — Parallel development playbook

**Design.** The playbook takes two independently testable tasks and assigns each agent one router and its tests. It defines the route contracts up front. The coordinator prepares shared validation and test isolation, integrates both features in the UI, reviews each API diff, and reruns checks across the app. The outputs are both changes in a single working tree and a recorded verification result. [Parallel playbook](docs/parallel-workflow.md)

**Before and after.** A single-agent run would finish one API before starting the next. In this run, two Codex agents worked concurrently on separate routers and test modules while the coordinator implemented the shared UI. Exclusive file ownership avoided merge conflicts. Agreeing on response shapes first reduced the risk of UI integration breaking. The integrated checks covered the shared contracts.

**How it was used.** The Notes agent added update and delete endpoints and tested validation and persistence. The Notes interface updates immediately during an edit or delete, restores the previous view on failure, and retains the edit draft when a save fails. The Action Items agent added the completion filter and a batch endpoint. The UI supports All, Open, and Completed views and sends selected IDs together. The batch returns completed items in first-seen request order, handles retries, and rolls back the transaction if any ID is missing. The UI retains the selection after a failed request so it can be retried.

## Verification

- 14 backend pytest checks passed.
- Two frontend tests passed using the Node test runner with simulated browser events and API responses.
- A FastAPI smoke test checked the served app, static assets, and both workflows against a temporary SQLite database.
- Black and Ruff passed on the changed Python files.
