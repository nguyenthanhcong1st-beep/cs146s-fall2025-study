# Week 7

Week 7 uses FastAPI, SQLite and a static frontend. The four GitHub PR links and review notes are in [writeup.md](writeup.md).

## Run locally on this Windows setup

The Week 6 test environment on drive D already contains the runtime and test dependencies.

~~~powershell
Set-Location D:\Stanford\cs146s\week7
$python = 'D:\Codex\2026-12-03\https-themodernsoftware-dev-fall2025-zarsrc-30\work\week6-test-venv\Scripts\python.exe'
& $python -B -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
~~~

Open [the app](http://127.0.0.1:8000/) or [interactive API docs](http://127.0.0.1:8000/docs). Run commands from `week7/` because the starter resolves its static assets and database paths relative to that directory. The default database is `data/app.db`. Set `DATABASE_PATH` before starting the server to use another SQLite file.

## API changes

| Feature | Endpoints and behavior |
| --- | --- |
| Notes and Action Items | `DELETE /notes/{id}` and `DELETE /action-items/{id}` return `204` on success or `404` for missing records. The create and PATCH endpoints validate text and reject empty or null edits. |
| Action extraction | `GET /notes/{id}/action-items/preview` returns suggestions without writing to the database. |
| Tags | `GET /tags/`, `POST /tags/` with `{"name":"project"}`, and `DELETE /tags/{id}` manage tags. `GET /notes/{id}/tags` lists tags on the note. `PUT /notes/{id}/tags/{tag_id}` attaches and `DELETE` on the same path detaches. |
| Pagination | `GET /notes/` and `GET /action-items/` accept a non-negative `skip` offset and a `limit` from 0 to 200. Prefix `sort` with `-` for descending order. Equal sort values are ordered by ID. |

New tag tables are created when the app starts. The existing Notes and Action Items table definitions can remain in place.

## Test

Run from `week7/` with the same Python path.

~~~powershell
& $python -B -m pytest -q -p no:cacheprovider backend/tests
node --check frontend/app.js
~~~

The API tests use temporary SQLite databases.
