import sqlite3

import pytest
from fastapi.testclient import TestClient

from ..app.main import app
from ..app.routers import action_items
from ..app.services.extract import InvalidOllamaOutput, OllamaUnavailable


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "week2.db"
    monkeypatch.setenv("CS146S_WEEK2_DB_PATH", str(path))
    return path


@pytest.fixture
def client(db_path):
    with TestClient(app) as test_client:
        yield test_client


def test_extraction_list_notes_and_update_checklist(client, monkeypatch):
    monkeypatch.setattr(action_items, "extract_action_items_llm", lambda _text: ["Send slides"])
    prior_note = client.post("/notes", json={"content": "Previous note"}).json()
    response = client.post(
        "/action-items/extract-llm", json={"text": "Please send slides.", "save_note": True}
    )
    assert response.status_code == 200
    result = response.json()
    note_id = result["note_id"]
    assert [note["id"] for note in client.get("/notes").json()] == [note_id, prior_note["id"]]
    assert client.get(f"/notes/{note_id}").json()["content"] == "Please send slides."

    item = result["items"][0]
    assert item["text"] == "Send slides"
    update = client.post(f"/action-items/{item['id']}/done", json={"done": True})
    assert update.json() == {"id": item["id"], "done": True}
    assert client.get("/action-items", params={"note_id": note_id}).json()[0]["done"] is True
    assert client.post("/action-items/999/done", json={}).status_code == 404


def test_rules_work_without_ollama_and_do_not_save_a_note(client):
    response = client.post("/action-items/extract", json={"text": "- Write tests"})
    assert response.status_code == 200
    assert response.json()["note_id"] is None
    assert response.json()["items"][0]["text"] == "Write tests"
    assert client.get("/notes").json() == []
    assert client.post("/action-items/extract", json={"text": " "}).status_code == 400
    assert client.post("/action-items/extract", json={"text": []}).status_code == 422


@pytest.mark.parametrize(("error", "status"), [(OllamaUnavailable, 503), (InvalidOllamaOutput, 502)])
def test_llm_failure_does_not_save_data(client, monkeypatch, error, status):
    def fail(_text):
        raise error("Example Ollama failure.")

    monkeypatch.setattr(action_items, "extract_action_items_llm", fail)
    response = client.post(
        "/action-items/extract-llm", json={"text": "Write tests", "save_note": True}
    )
    assert response.status_code == status
    assert response.json()["detail"] == "Example Ollama failure."
    assert client.get("/notes").json() == []
    assert client.get("/action-items").json() == []


def test_database_failure_rolls_back_the_note_and_all_items(client, db_path):
    # Trigger a failure after the note and first item have been inserted.
    connection = sqlite3.connect(db_path)
    try:
        connection.execute(
            """
            CREATE TRIGGER reject_item BEFORE INSERT ON action_items
            WHEN NEW.text = 'Rejected'
            BEGIN SELECT RAISE(ABORT, 'rejected by test'); END
            """
        )
    finally:
        connection.close()
    response = client.post(
        "/action-items/extract", json={"text": "- Keep this\n- Rejected", "save_note": True}
    )
    assert response.status_code == 500
    assert response.json()["detail"] == "Unable to access saved data."
    assert client.get("/notes").json() == []
    assert client.get("/action-items").json() == []
