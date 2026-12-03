---
name: cs146s-week4-sync-api
description: Synchronize the CS146S Fall 2025 Week 4 Notes and Action Items API guide with FastAPI OpenAPI after changing a route, query parameter, or schema.
---

Work in `week4/`. Take the changed endpoints as input, defaulting to the Notes and Action Items routers for a full sync.

1. Read the actual schema with `python -B -c "import json; from backend.app.main import app; print(json.dumps(app.openapi(), indent=2))"`. This reads OpenAPI without starting the server or opening SQLite.
2. Compare paths, methods, parameters, status codes, and model fields with `docs/API.md`. Check router code or API tests for runtime behavior that OpenAPI does not express.
3. Update the guide with the operation and a usable example when behavior changes. Preserve accurate content. Label runtime-only details separately from generated schema. Avoid modifying app code to make the docs match.
4. Compare the resulting guide with the schema again. Report changed operations and examples checked, or report that the guide is already current.

Use existing tooling and keep the update confined to the API guide.
