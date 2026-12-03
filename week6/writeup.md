# Week 6 Write-up

## Submission details

| Field | Entry |
| --- | --- |
| Name | Nguyễn Thành Công |
| SUNet ID | Self-study copy. Add your ID if submitting for grading. |
| Time spent | Student time was not recorded. |
| AI coding tool | OpenAI Codex |
| References | [Week 6 assignment](assignment.md) · [Semgrep quickstart](https://docs.semgrep.dev/getting-started/quickstart) · [Ruff rules](https://docs.astral.sh/ruff/rules/) · [OSV API](https://google.github.io/osv.dev/post-v1-querybatch/) |

## Findings overview

I compared the tracked starter from commit `ca2df55` with the modified Week 6 tree. After the user temporarily turned off Smart App Control, Semgrep Community Edition 1.188.0 completed both local scans. The two scans used identical downloaded rules from `p/default` and `p/secrets`, ran 493 rules on 19 files each, and reported no scan errors. The course command `semgrep ci --subdir week6` uses a CI policy. This run used the public rules locally with metrics disabled.

| Category | Check | Starter | After changes |
| --- | --- | --- | --- |
| Semgrep SAST | Community Code rules | 5 findings | 0 findings |
| Additional Python SAST | Ruff security rules with inline suppressions ignored | 6 findings in application code | 0 findings under those rules |
| Frontend | Focused local search and manual flow review | Database-supplied note content rendered through an HTML sink | The HTML sink was removed. |
| Secrets | Semgrep `p/secrets` plus a local, filename-only search | 0 Semgrep findings. The local check identified one credential-shaped training placeholder. | 0 Semgrep findings and 0 matches in the local check |
| SCA | OSV queries for PyPI names and versions | 53 package-advisory matches across 6 of the 9 directly pinned packages | 0 records for the 17 runtime packages in the resolved Python 3.12 install plan |

The starter token was explicitly labeled as a training example. I removed the unused value and did not send it for validation. Ruff also flagged MD5 in a demonstration endpoint. That rule identified a weak primitive, but the app did not use it for authentication or integrity. I removed the demo with the other diagnostic routes. Static checks and advisory queries cover only their configured rules and database.

## Fix 1 — Database queries and ordering

- **Location** — Starter `backend/app/routers/notes.py:69–92`. Replacement in `backend/app/routers/notes.py:11–43`. The companion sorting change is in `backend/app/routers/action_items.py:11–41`.
- **Category** — SQL injection. Semgrep `avoid-sqlalchemy-text` at starter line 71 and Ruff `S608`.
- **Risk** — The starter exposed a second search route that composed SQL from a request parameter. That broke the boundary between query structure and user data.
- **Before → after** — Codex removed the redundant unsafe route. The existing `GET /notes/` search now uses SQLAlchemy column expressions with bound values and literal matching for percent signs and underscores. Both list routes now resolve sort names through explicit column maps and reject negative pagination values.
- **Mitigation and verification** — SQLAlchemy binds the search value separately from the statement. The client can select a known sort column and direction. Regression tests check literal punctuation, valid sorts, fallback behavior, and pagination bounds.

## Fix 2 — Public diagnostic routes

- **Location** — Starter `backend/app/routers/notes.py:95–132`. The remaining Notes routes are in `backend/app/routers/notes.py:20–75`.
- **Category** — Semgrep `eval-detected` (line 104), `subprocess-shell-true` (line 112), and `dynamic-urllib-use-detected` (line 120). Ruff also identified these patterns and a weak hash primitive. Manual review identified unrestricted file reads.
- **Risk** — Public diagnostic handlers exposed capabilities unrelated to storing and retrieving notes. They could run code under the server account, use its network access, or read files available to that account.
- **Before → after** — Codex removed the diagnostic handlers and their imports. The OpenAPI regression test checks the supported Notes routes and their normal behavior is still covered.
- **Mitigation and verification** — Removing the routes removes the server entry points. The standard Notes API still supports listing, creating, retrieving, and patching notes.

## Fix 3 — Cross-origin policy

- **Location** — Starter `backend/app/main.py:22–28`. The patched app configures only same-origin browser access.
- **Category** — Semgrep `wildcard-cors` at starter line 24.
- **Risk** — A wildcard origin policy combined with credentialed access gives other origins broader browser access than this app needs.
- **Before → after** — Codex removed the wildcard CORS middleware. The bundled frontend already calls the API on the same origin.
- **Mitigation and verification** — The app no longer returns permissive CORS headers. A regression test verifies that a request from an unrelated origin receives no CORS permission.

## Additional remediation

### Notes rendering

- **Location** — Starter `frontend/app.js:9–15`. Updated `frontend/app.js:7–18`.
- **Category** — Stored cross-site scripting risk identified by local static source review.
- **Risk** — The client interpolated database-supplied note fields into HTML, allowing content to be parsed as markup.
- **Before → after** — Codex kept the bold title element and assigns its text with `textContent`. Note body content is appended with `document.createTextNode`. List clearing uses `replaceChildren`.
- **Mitigation and verification** — The browser treats both fields as text. A Node-based rendering check verified that ordinary punctuation and angle brackets remain literal while the title remains bold.

### Credentials and dependencies
- Removed the unused credential-shaped placeholder from `backend/app/services/extract.py`. The extraction behavior still passes its original test.
- Replaced obsolete pins in `requirements.txt`. FastAPI moved from 0.65.2 to 0.165.0, Pydantic from 1.5.1 to 2.11.7, SQLAlchemy from 1.3.23 to 2.0.43, and Uvicorn from 0.11.8 to 0.35.0. The manifest now explicitly pins Starlette 1.10.0, h11 0.16.0, and python-dotenv 1.2.4. Removed unused Requests, PyYAML, Jinja2, MarkupSafe, and Werkzeug. Example advisories for the old versions appear in the OSV records for [Pydantic](https://osv.dev/vulnerability/GHSA-5jqp-qgf6-3pvh), [PyYAML](https://osv.dev/vulnerability/GHSA-6757-jp84-gxfx), and [Jinja2](https://osv.dev/vulnerability/GHSA-cpwx-vrp4-4pq7).

## Verification

I installed the updated manifest into a separate, approved Python 3.12 test environment on drive D. `pip check` and all seven backend tests passed. A smoke test with temporary SQLite verified app startup, the served frontend files, Notes search, and Action Item completion and reopening. JavaScript syntax and the text-rendering test passed in Node. Black and Ruff passed on the changed Python files.

From `week6/`, with the test environment selected, the application checks are:

~~~powershell
python -m pip check
python -B -m pytest -q -p no:cacheprovider backend/tests
python -B -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
~~~

From the repository root, the equivalent local scan can fetch the same rule bundles directly from the registry:

~~~powershell
$env:PYTHONUTF8 = '1'
semgrep scan --config p/default --config p/secrets --metrics off --disable-version-check --no-git-ignore week6
~~~
