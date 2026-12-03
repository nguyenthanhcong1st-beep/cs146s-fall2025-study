# Week 2 — Action Item Extractor

This local FastAPI and SQLite app turns meeting notes into a checklist. **Extract** uses rules and works offline with no model. **Extract LLM** sends the notes to Ollama for structured extraction. Select **Save as note** to retain the original text, and use **List Notes** to view saved notes newest first. Check an item to save its completion state.

## Run on Windows

From the repository root, install the packages into the course environment if needed.

```powershell
conda run -n cs146s poetry install --no-interaction
```

For LLM extraction, start Ollama in one PowerShell window. The course machine already has the default model. On a fresh installation, run the pull command from a second window while Ollama is running.

```powershell
ollama serve
```

```powershell
ollama pull qwen2.5:1.5b
```

Start the app from the repository root in a second PowerShell window.

```powershell
conda run --no-capture-output -n cs146s python -m uvicorn week2.app.main:app --reload
```

Open [the app](http://127.0.0.1:8000/). Open [the interactive API docs](http://127.0.0.1:8000/docs) to see the request and response schemas.

## Configuration

| Setting | Default | Purpose |
| --- | --- | --- |
| `CS146S_OLLAMA_MODEL` | `qwen2.5:1.5b` | Choose a model available in Ollama. |
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Choose the Ollama server. |
| `CS146S_WEEK2_DB_PATH` | `week2/data/app.db` | Change the SQLite location. The app creates the parent directory and initializes the schema at startup. |

Set these in PowerShell before starting the app or add them to a local `.env` file. Extracted items are saved in SQLite. The **Save as note** checkbox controls whether the original text is also saved. The app makes no database changes for an extraction rejected by Ollama.

## API

| Method and path | Request | Result |
| --- | --- | --- |
| `POST /action-items/extract` | `{"text":"- Write tests","save_note":true}` | Extracts items with rules. |
| `POST /action-items/extract-llm` | Same as rule extraction. | Extracts items with Ollama using a JSON schema. |
| `GET /action-items` | Optional integer `note_id` query parameter. | Lists stored items, including completion state. |
| `POST /action-items/{id}/done` | `{"done":true}` | Updates an existing item's completion state. |
| `POST /notes` | `{"content":"Meeting notes"}` | Saves the note and returns its ID, content, and creation time. |
| `GET /notes` | None. | Lists all saved notes, newest first. |
| `GET /notes/{id}` | None. | Returns the saved note or HTTP 404. |

Both extraction endpoints return `{"note_id":1,"items":[{"id":1,"text":"Write tests"}]}`. When the note is not saved, `note_id` is `null`. Blank notes return HTTP 400. Malformed requests return HTTP 422. LLM extraction returns HTTP 503 when Ollama or the configured model is unavailable and HTTP 502 when Ollama cannot produce valid output.

## Tests

```powershell
conda run --no-capture-output -n cs146s python -m pytest week2/tests -q
```

The automated tests use a temporary database and mock Ollama. For a live check, try this note in the app and choose **Extract LLM**.

```text
Maya will send the budget by Friday.
Lee must schedule a review on Monday.
Jordan already completed the sales summary.
```

The first two lines are pending tasks. The last line describes completed work.
The default small model can still mistake descriptive or completed work for
pending tasks in some notes. Its checklist requires review.

[Ollama structured outputs](https://ollama.com/blog/structured-outputs)
