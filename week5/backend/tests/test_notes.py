import pytest


def test_create_and_list_notes(client):
    payload = {"title": "Test", "content": "Hello world"}
    r = client.post("/notes/", json=payload)
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["title"] == "Test"

    r = client.get("/notes/")
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1

    r = client.get("/notes/search/")
    assert r.status_code == 200

    r = client.get("/notes/search/", params={"q": "Hello"})
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1


def test_update_and_delete_note_persist_changes(client):
    original = client.post("/notes/", json={"title": "Original", "content": "Before"})
    preserved = client.post("/notes/", json={"title": "Keep", "content": "Independent note"})
    note_id = original.json()["id"]

    edited = client.put(
        f"/notes/{note_id}",
        json={"title": "Updated", "content": "  After  "},
    )
    expected = {"id": note_id, "title": "Updated", "content": "After"}
    assert edited.status_code == 200
    assert edited.json() == expected
    assert client.get(f"/notes/{note_id}").json() == expected
    assert client.get("/notes/search/", params={"q": "Updated"}).json() == [expected]

    deleted = client.delete(f"/notes/{note_id}")
    assert deleted.status_code == 204
    assert deleted.content == b""
    assert client.get(f"/notes/{note_id}").status_code == 404
    assert client.get("/notes/").json() == [preserved.json()]


def test_update_and_delete_missing_notes_return_404(client):
    updated = client.put("/notes/999", json={"title": "Missing", "content": "Missing"})
    deleted = client.delete("/notes/999")

    assert updated.status_code == 404
    assert deleted.status_code == 404
    assert updated.json() == deleted.json() == {"detail": "Note not found"}


@pytest.mark.parametrize(
    "invalid_payload",
    [
        {"title": " ", "content": "Updated"},
        {"title": "x" * 201, "content": "Updated"},
        {"title": "Updated", "content": " "},
        {"title": "Updated", "content": "x" * 10001},
        {"title": "Updated"},
    ],
)
def test_invalid_note_changes_leave_stored_data_unchanged(client, invalid_payload):
    original = client.post("/notes/", json={"title": "Original", "content": "Before"}).json()

    edited = client.put(f"/notes/{original['id']}", json=invalid_payload)
    created = client.post("/notes/", json=invalid_payload)

    assert edited.status_code == 422
    assert created.status_code == 422
    assert client.get("/notes/").json() == [original]
