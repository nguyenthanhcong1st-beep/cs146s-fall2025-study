# Week 4 API

When the app runs on port 8000, the interactive reference is at [`/docs`](http://127.0.0.1:8000/docs) and the schema is at [`/openapi.json`](http://127.0.0.1:8000/openapi.json).

| Method | Path | Input | Success |
| --- | --- | --- | --- |
| GET | `/notes/` | — | `200`, array of notes |
| POST | `/notes/` | JSON with `title` and `content` strings | `201`, created note |
| GET | `/notes/search/` | Optional string query parameter `q` | `200`, array of notes |
| GET | `/notes/{note_id}` | Integer `note_id` | `200`, note |
| GET | `/action-items/` | — | `200`, array of action items |
| POST | `/action-items/` | JSON with a `description` string | `201`, new open action item |
| PUT | `/action-items/{item_id}/complete` | Integer `item_id` | `200`, completed action item |

A note has integer `id` and strings `title` and `content`. An action item has integer `id`, string `description`, and boolean `completed`.

FastAPI returns `422` on request validation errors, such as a missing required field or a non-integer path ID. At runtime a missing note ID returns `404` with `{"detail":"Note not found"}`. An unknown action item returns `404` with `{"detail":"Action item not found"}`.

## Search notes

Search matches a substring of the title or content. It trims surrounding whitespace and uses SQLite case-insensitive matching for ASCII letters. Other characters retain SQLite's default case behavior. Percent signs and underscores match literally. An empty or omitted query returns all notes. A query with no matches returns `[]`.

~~~powershell
$base = 'http://127.0.0.1:8000'
Invoke-RestMethod -Uri "$base/notes/" -Method Post -ContentType 'application/json' -Body '{"title":"Planning","content":"Review the ROADMAP"}'
Invoke-RestMethod -Uri "$base/notes/search/?q=roadmap"
~~~

The search response includes the note created in the example. To search for a literal percent sign, request `/notes/search/?q=%25`.
