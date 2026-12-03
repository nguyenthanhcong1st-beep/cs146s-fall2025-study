# Week 5

This FastAPI and SQLite app serves a static frontend. Notes can be created, edited, and deleted. Action Items can be filtered by completion status and completed individually or in groups.

## Run on this Windows setup

Use the Python and dependencies already on drive D. From PowerShell:

~~~powershell
Set-Location D:\Stanford\cs146s\week5
$env:PYTHONPATH = 'D:\Apps\Miniforge3\envs\cs146s\Lib\site-packages'
& 'D:\Apps\Python312\python.exe' -B -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
~~~

Open [the app](http://127.0.0.1:8000/) or [the interactive API reference](http://127.0.0.1:8000/docs). The app defaults to `data/app.db`. Set `DATABASE_PATH` in the current PowerShell session to use a different local SQLite file.

On a system where `python` already has the project dependencies, run `python -m uvicorn backend.app.main:app` from `week5/`. The included Makefile also has `run`, `test`, `format`, and `lint` targets for POSIX shells.

## Test

From the same Week 5 directory and configured PowerShell session:

~~~powershell
& 'D:\Apps\Python312\python.exe' -B -m pytest -q -p no:cacheprovider backend/tests
node --check frontend/app.js
node --test frontend/tests/app.test.cjs
~~~

The backend tests use temporary SQLite databases. The frontend tests use the Node test runner and simulate the browser DOM and API responses.

## Week 5 workflows

Start a Codex session in `week5/` to use the [verification skill](.agents/skills/cs146s-week5-verify/SKILL.md) by asking for `$cs146s-week5-verify`. The [parallel development playbook](docs/parallel-workflow.md) describes how to split independent tasks between agents. The [write-up](writeup.md) records how these workflows were used.
