# Week 2 Write-up

## Submission details

| Field | Entry |
| --- | --- |
| Name | Nguyễn Thành Công |
| SUNet ID | Student to supply for course submission. |
| Time spent | Student time was not recorded. |
| AI assistance | OpenAI Codex completed this local self-study version. The course handout specifies Cursor. |

[Week 2 handout](assignment.md) · [Ollama structured outputs](https://ollama.com/blog/structured-outputs)

Original request to Codex

> hoàn thành tuần 2 cho tôi

The exercise prompts below are the implementation briefs reconstructed from the handout and the work performed under that request.

## Exercise 1 — Scaffold a new feature

**Prompt**

```text
Read the existing heuristic extractor. Add an independent Ollama-backed
extractor that takes meeting notes and yields an ordered JSON array of
pending tasks. Retain the language, owner, and due date from the notes.
Skip completed work. Use a model that can run on this 8 GB Windows PC.
Validate Ollama's response and handle blank input and upstream errors.
```

**Generated code**

- `app/services/extract.py`, lines 33–133. Ollama model and prompt, structured output, error handling, and shared ordered deduplication.

## Exercise 2 — Add unit tests

**Prompt**

```text
Add pytest cases for bullet lists, checked and unchecked items,
keyword-prefixed tasks and empty input. Mock the Ollama boundary so the
tests run offline. Verify JSON types, output cleanup and model errors.
Keep the existing heuristic test.
```

**Generated code**

- `tests/test_extract.py`, lines 27–83. Mocked Ollama responses, schema assertions, duplicate removal, blank inputs and invalid responses.
- `tests/test_api.py`, lines 11–88. Isolated SQLite fixtures, endpoint behavior, save failures and transaction rollback.

## Exercise 3 — Refactor the backend

**Prompt**

```text
Separate FastAPI request and response models from SQLite access. Initialize
storage during app startup, close connections after use, preserve the
existing database schema, and save each optional source note and its
items atomically. Keep the original routes working and give validation,
missing records and service failures clear HTTP responses.
```

**Generated and modified code**

- `app/schemas.py`, lines 4–42. Typed requests and responses.
- `app/db.py`, lines 12–108. SQLite configuration, connection cleanup, transaction boundaries and persistence.
- `app/main.py`, lines 19–43. App startup, database errors and static files.
- `app/routers/action_items.py`, lines 24–64. Shared extraction, typed route contracts and errors.
- `app/routers/notes.py`, lines 9–27. Typed create, list and detail routes.

## Exercise 4 — Use an agent to integrate the feature

**Prompt**

```text
Add a separate Ollama extraction endpoint and GET /notes. Connect them to
Extract LLM and List Notes buttons. Keep the original rule-based button and
completion checkboxes. Render notes and generated items as text. Check the
browser flow against a running FastAPI server and an isolated database.
```

**Generated and modified code**

- `app/routers/action_items.py`, lines 42–49, and `app/routers/notes.py`, lines 17–19. New endpoints.
- `frontend/index.html`, lines 21–41. Text entry, extraction controls and saved notes.
- `frontend/app.js`, lines 11–95. API requests, checklist interactions, saved notes and status feedback.
- `tests/test_api.py`, lines 24–66. Extraction, list, completion and error checks.

## Exercise 5 — Document the app

**Prompt**

```text
Write the Week 2 README from the final code. Include the purpose of each
button, Windows setup, Ollama and SQLite settings, API methods and response
shapes, and how to run pytest. Explain which tests use mocked Ollama and
give a sample for checking the real model.
```

**Generated documentation**

- `README.md`, lines 1–73. Overview, setup, configuration, API and testing.

## Verification

- `python -m pytest week2/tests -q` passed 15 tests. The automated tests used mocked Ollama responses or an isolated SQLite file.
- `python -m ruff check week2` and `node --check week2/frontend/app.js` passed.
- In the browser, Extract created two rule-based items. Checking one item updated its completion state. Extract LLM used local `qwen2.5:1.5b` to return the two pending tasks in the README example and omit the completed sales summary. List Notes displayed both saved source notes in newest-first order.
- Some completed-only or descriptive test notes still yielded a false-positive item from the small model. JSON validation checks the shape of the answer, and the checklist still needs human review.
