# Week 8 Write-up

| Field | Entry |
| --- | --- |
| Name | Nguyễn Thành Công |
| SUNet ID | Self-study copy. Add your ID if submitting for grading. |
| Development tools | Codex and Bolt.new |
| Time spent | Student time was not recorded. Measured local run and verification times appear below. |
| References | [Assignment](assignment.md) · [Bolt introduction](https://support.bolt.new/get-started/intro-bolt) · [Bolt project](https://bolt.new/~/sb1-qdzjpqnz) |

## App concept

**Pocket Planner** is a Vietnamese task tracker. A task has a title, optional notes, and an open or completed state. All three versions let the user add a task, display it, edit it, complete or reopen it, filter the list, and delete it after confirmation. Each version stores data on the server and keeps it after a restart. The three versions have independent stores.

## Version 1 — FastAPI and SQLite

| Field | Entry |
| --- | --- |
| Folder | [python-fastapi](python-fastapi/README.md) |
| AI tool | Codex |
| Stack | Python 3.12, FastAPI, Pydantic, Uvicorn, HTML/CSS and vanilla JavaScript |
| Persistence | SQLite through Python’s standard-library `sqlite3` |
| Local URL | `http://127.0.0.1:4174/` |

A JSON API serves the browser UI. A short-lived SQLite connection wraps each operation in a transaction. The app creates its table during startup, and the browser only updates its list after the server accepts the change.

**Prompting and fixes.** The implementation brief specified isolated storage, exact request fields, validation limits, and the required empty, completed, and error states. An app factory allowed the smoke tests to create and reopen a temporary database. Separate HTTP checks confirmed the runtime, static assets, status codes, and actual persistence across process restarts.

**Measured verification.** First successful local HTTP response in about **0.76 s**. The complete CRUD and restart check took about **1.88 s**.

## Version 2 — Java and server-rendered HTML

| Field | Entry |
| --- | --- |
| Folder | [java-http](java-http/README.md) |
| AI tool | Codex |
| Stack | JDK 17, `jdk.httpserver`, server-rendered HTML and CSS |
| Persistence | UTF-8 Java Properties file, updated with an atomic move |
| Local URL | `http://127.0.0.1:4175/` |

The Java server renders the editor, list, and filters. It accepts standard HTML form submissions and redirects after writes. Deletion opens a confirmation page. The app does not require a client JavaScript bundle.

**Prompting and fixes.** The brief required JDK-only code, UTF-8, and a file store that writes before replacing the live data. The tests checked form errors, escaped text in rendered HTML, successful filters, and a fresh Java process reopening the same file.

**Measured verification.** First successful local response in about **2.07 s**, including JDK source launch. The complete CRUD and restart check took about **3.88 s**.

## Version 3 — Bolt, Node.js, and native Web Components

| Field | Entry |
| --- | --- |
| Folder | [bolt-node](bolt-node/README.md) |
| AI tool | [Bolt.new](https://bolt.new/~/sb1-qdzjpqnz), with Codex review after export |
| Stack | Node.js, `node:http`, `node:fs`, native Web Components, HTML/CSS |
| Persistence | Server-side JSON with atomic replacement |
| Local URL | `http://127.0.0.1:4173/` |

Bolt generated the Node project, including the HTTP server, JSON store, responsive UI, and initial README. I checked the preview and downloaded the generated source. The first archive still contained the starter, so I exported again after the completed preview and checked that the new archive contained the server, store, and frontend.

**Prompting and fixes.** The prompt named the task object, exact Vietnamese controls, a dependency-free Node stack, and file persistence that works after export. Bolt spotted that a partial status update needed to preserve the other fields. After export, I moved the file read after body parsing, made the status button send only the changed field, reset the delete dialog result on open, and moved task rendering into a native custom element. The local app binds to loopback by default.

**Measured verification.** First successful local HTTP response in about **0.19 s**. The complete CRUD and restart check took about **0.80 s**, including two parallel updates of different fields on one record.

## Verification and delivery

I checked all three versions in a real browser. Each could add, edit, complete, filter and show a previously completed task after reload. The Java server and both JSON APIs also passed deletion, validation, and restart checks using disposable storage. The Bolt variant’s delete dialog was checked for cancellation. The timing figures describe measured local runtime and test sessions. Implementation and generation times were not tracked.

All versions run locally, with no public deployment. Each project folder has source code and its own README. The Bolt project remains unpublished.
