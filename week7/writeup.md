# Week 7 Write-up

| Field | Entry |
| --- | --- |
| Name | Nguyễn Thành Công |
| SUNet ID | Self-study copy. Add your ID if submitting for grading. |
| Time spent | Student time was not recorded. |
| AI development tool | Codex |
| References | [Assignment](assignment.md) · [Graphite AI review setup](https://graphite.com/docs/ai-reviews-setup) |

The four [GitHub pull requests](https://github.com/nguyenthanhcong1st-beep/cs146s-fall2025-study/pulls) form a stack. Each PR targets its immediate predecessor and shows the diff for one task. The first PR targets a dedicated review base created from the starter backend.

## PR 1 — Validate API inputs and add deletion endpoints

**GitHub** [PR #1](https://github.com/nguyenthanhcong1st-beep/cs146s-fall2025-study/pull/1) · **Base** `cs146s/week7-base` · **Head** `cs146s/week7-01-api` · **Commit** [`a0ef0a9`](https://github.com/nguyenthanhcong1st-beep/cs146s-fall2025-study/commit/a0ef0a9c5ccaa5783992c4f81f7c556675b2f929)

**Implementation brief.** Add deletion for Notes and Action Items. Validate and trim inputs, distinguish invalid input from missing rows, and test that rejected updates leave stored data intact.

**Description.** Add `DELETE /notes/{note_id}` and `DELETE /action-items/{item_id}`. Reuse each router's existing lookup behavior for `404`, and return an empty `204` when deletion succeeds. Validate text length, SQLite-compatible path IDs, and PATCH payloads. Reject empty edits and explicit null values and require JSON booleans for completion updates. Isolate SQLite fixtures so that Windows releases each test database cleanly.

**Testing.** `python -B -m pytest -q -p no:cacheprovider backend/tests` passed 9 tests at the branch tip. The new tests check create and patch validation, rollback of rejected input, deletion, missing IDs, and isolation from other rows.

**Review notes and tradeoffs.** I reviewed the validation paths and checked that an omitted PATCH field leaves its stored value intact, while explicit null receives `422`. That is a deliberate API tightening. I also verified the empty `204` body and used a second record to catch deletion that affects unrelated data. Deletion is exposed through the API.

## PR 2 — Recognize Markdown tasks and preview extracted items

**GitHub** [PR #2](https://github.com/nguyenthanhcong1st-beep/cs146s-fall2025-study/pull/2) · **Base** `cs146s/week7-01-api` · **Head** `cs146s/week7-02-extraction` · **Commit** [`2286e18`](https://github.com/nguyenthanhcong1st-beep/cs146s-fall2025-study/commit/2286e182cac94af1fa1794acd14893c558330cf0)

**Implementation brief.** Extend the existing action extractor for Markdown tasks, ignore completed items and fenced examples, and expose a read-only preview from a note.

**Description.** Preserve the existing `TODO:`, `ACTION:`, and exclamation-ending patterns. Handle numbered and bullet lists and unchecked task boxes. Skip checked and empty boxes and fenced code blocks. Deduplicate suggestions by normalized whitespace and Unicode case while preserving the first spelling and order. Add `GET /notes/{note_id}/action-items/preview`.

**Testing.** The same full-suite command passed 12 tests. Added tests cover numbered and unchecked tasks, duplicates, completed tasks, matching fence lengths and types, and repeated preview calls that leave Action Items empty.

**Review notes and tradeoffs.** I checked the case where a shorter run of backticks appears inside a longer fence. It must not close the outer fence. The preview remains read-only, so repeated requests produce suggestions without creating duplicate records. Extraction applies deterministic heuristics and gives no confidence score.

## PR 3 — Add tags and note relationships

**GitHub** [PR #3](https://github.com/nguyenthanhcong1st-beep/cs146s-fall2025-study/pull/3) · **Base** `cs146s/week7-02-extraction` · **Head** `cs146s/week7-03-tags` · **Commit** [`82f1789`](https://github.com/nguyenthanhcong1st-beep/cs146s-fall2025-study/commit/82f1789179dbcb85f63b99c1bb3a9b4474c9f5b2)

**Implementation brief.** Add a relationship with an additive SQLite schema and expose API operations for both the tags and their links to notes.

**Description.** Introduce a `Tag` model and a many-to-many `note_tags` table. Add endpoints to create, list, and delete tags and to list, attach, or detach tags on a note. Enforce a unique normalized tag name. Use a composite key and conflict handling to make repeated attachments idempotent. SQLite foreign keys clean up link rows when either parent is deleted.

**Testing.** The full suite passed 15 tests. The new tests cover one-to-many on both sides of the association, duplicate tag names, repeated attach and detach, missing rows, and delete cleanup. An app-startup check used a separate SQLite database populated with the starter schema and data. Old notes persisted and could be tagged without rewriting their tables.

**Review notes and tradeoffs.** SQLite requires foreign-key enforcement for each connection. I verified that both the runtime and test engine install the same connection hook and that deleting either parent preserves the other. Tag operations are available through the API and use SQLite's conflict handling.

## PR 4 — Stabilize ordering and cover pagination boundaries

**GitHub** [PR #4](https://github.com/nguyenthanhcong1st-beep/cs146s-fall2025-study/pull/4) · **Base** `cs146s/week7-03-tags` · **Head** `cs146s/week7-04-pagination` · **Commit** [`2eed60d`](https://github.com/nguyenthanhcong1st-beep/cs146s-fall2025-study/commit/2eed60d707276bd3089f15c8f7e312db4c841d32)

**Implementation brief.** Seed deterministic fixtures and exercise filtering, sorting, and page boundaries on Notes and Action Items. Correct behavior that makes page results unstable.

**Description.** Bound `skip` and `limit`, and allow only actual column names for sorting. Use ID as the secondary key in the same direction as the primary sort. Preserve the newest-first fallback on unknown keys. Add tests for both sort directions, ties, adjacent and empty pages, invalid bounds, and filters before pagination.

**Testing.** The full suite passed 28 tests, including 13 pagination and sorting cases. Ruff and Black checks for touched Python files and `node --check frontend/app.js` passed. A smoke test also checked startup, OpenAPI, and static assets.

**Review notes and tradeoffs.** I checked that the test rows actually share timestamps and duplicate labels. Distinct values would let a nondeterministic query pass an ordered-page test. Stable ordering applies to a fixed dataset. Offset-based pages can still shift while records are added or removed.

## Reflection

The local review concentrated on API behavior, unintended writes, SQLite constraints, and whether each regression test would fail for a plausible implementation mistake. The strongest examples were the explicit-null PATCH behavior in PR 1, the longer Markdown fence in PR 2, per-connection foreign keys in PR 3, and the identical timestamps in PR 4.

Graphite AI review is pending GitHub App setup for the study repository. The four pull requests and manual review notes are available above. Specific findings from Graphite will be compared against the same branch diff and checked against the regression tests.

Open the Files changed tab on each PR to inspect its task diff.
