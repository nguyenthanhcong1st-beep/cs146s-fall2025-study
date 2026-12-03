# Week 4 Write-up

## Submission details

| Field | Entry |
| --- | --- |
| Name | Nguyễn Thành Công |
| SUNet ID | Self-study copy. Add your ID if submitting for grading. |
| Time spent | Student time was not recorded. |
| AI assistance | OpenAI Codex implemented and verified the self-study version. |
| Tooling adaptation | Two repository-scoped Codex skills serve as the reusable workflows described in the Claude Code assignment. |

## Automation #1 — Feature verification

**Design inspiration.** Anthropic recommends giving the coding agent a concrete check it can rerun. I applied that pattern with a targeted pytest regression followed by the full Week 4 suite. [Claude Code best practices](https://code.claude.com/docs/en/best-practices)

**Design.** The input is a requested behavior and any compatibility constraints. The skill runs the starter suite, adds a regression with controlled fixtures, checks that it detects the gap, and reruns the focused and full suites after implementation. The output includes the baseline, final checks, and any environment blockers. [Feature verification skill](../.agents/skills/cs146s-week4-test-feature/SKILL.md)

**How to run.** Open the repository in Codex and prompt it with “Use $cs146s-week4-test-feature to verify note search.” From the repository root, the checks are:

~~~powershell
Set-Location week4
python -B -m pytest -q -p no:cacheprovider backend/tests/test_notes.py
python -B -m pytest -q -p no:cacheprovider backend/tests
node --check frontend/app.js
~~~

The API tests create isolated temporary SQLite databases. Review the selected changes with `git diff` and revert only the feature or test hunks you intend to undo. The workflow needs no database migration.

**Before and after.** The starter test checked that search returned at least one note. The reusable workflow checks exact results against independently seeded notes and runs all Week 4 endpoint and extraction tests after each change.

**How it enhanced the starter.** I ran the starter tests and found a Windows file-lock error during SQLite fixture cleanup. The updated fixture disposes the connection pool, clears the dependency override, and keeps endpoint tests independent of the normal app database. The new search tests caught two failures on the starter: surrounding spaces prevented matches, and percent signs acted as wildcards. I updated `GET /notes/search/` to trim the query and match literal substrings in titles and content, using SQLite's case-insensitive matching for ASCII letters. The Notes UI now exposes Search and Clear, keeps the active filter after adding a note, and reports a request failure or an empty result. All five Week 4 tests and the JavaScript syntax check passed.

## Automation #2 — API documentation sync

**Design inspiration.** The Week 4 docs-sync example suggests deriving an API guide from OpenAPI. Anthropic's advice to turn recurring procedures into skills informed how I packaged the workflow. [Week 4 assignment](assignment.md) · [Claude Code best practices](https://code.claude.com/docs/en/best-practices) · [Codex skills](https://learn.chatgpt.com/docs/build-skills)

**Design.** The input is a changed endpoint or the full Notes and Action Items API. The skill reads `app.openapi()` to check paths, parameters, bodies, response codes, and fields. It uses route code and API tests for runtime behavior that OpenAPI does not describe, updates the Markdown guide, and rechecks the result. The output is the updated guide and a summary of the operations checked. [API documentation sync skill](../.agents/skills/cs146s-week4-sync-api/SKILL.md)

**How to run.** Open the repository in Codex and prompt it with “Use $cs146s-week4-sync-api to sync the Notes and Action Items documentation.” From the repository root, this command prints the schema the skill uses:

~~~powershell
Set-Location week4
python -B -c "import json; from backend.app.main import app; print(json.dumps(app.openapi(), indent=2))"
~~~

The command prints JSON without starting Uvicorn or opening the app database. The documentation review is confined to `week4/docs/API.md`. To roll back a documentation change, review that file's Git diff and revert the relevant hunks.

**Before and after.** The starter asked developers to compare docs with the live API manually. The workflow now gets the schema directly from FastAPI and gives developers one guide with methods, routes, inputs, and response shapes.

**How it enhanced the starter.** I created the API guide from the generated schema and compared its seven operations with FastAPI. I documented the search and clear behavior, a PowerShell example for creating and finding a note, and how to encode a literal percent sign. [Week 4 API guide](docs/API.md)

## Local verification on Windows

The installed Conda interpreter was blocked from loading a Windows extension. I verified the work with the existing Python 3.12 interpreter and the already-installed packages on drive D. For this machine, set the package path in the current PowerShell session and use the standalone interpreter:

~~~powershell
Set-Location D:\Stanford\cs146s\week4
$env:PYTHONPATH = 'D:\Apps\Miniforge3\envs\cs146s\Lib\site-packages'
& 'D:\Apps\Python312\python.exe' -B -m pytest -q -p no:cacheprovider backend/tests
& 'D:\Apps\Python312\python.exe' -B -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
~~~

With the app running, open [the starter app](http://127.0.0.1:8000/) to try the Notes search.
