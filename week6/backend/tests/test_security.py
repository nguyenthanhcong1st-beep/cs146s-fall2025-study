def test_openapi_exposes_only_supported_notes_operations(client):
    paths = set(client.get("/openapi.json").json()["paths"])
    assert {path for path in paths if path.startswith("/notes/")} == {
        "/notes/",
        "/notes/{note_id}",
    }


def test_note_search_preserves_literal_punctuation(client):
    for title in ("R&D's 100% plan", "Other notes"):
        response = client.post("/notes/", json={"title": title, "content": "Planning"})
        assert response.status_code == 201

    response = client.get("/notes/", params={"q": "r&d's 100%", "sort": "title"})
    assert response.status_code == 200
    assert [note["title"] for note in response.json()] == ["R&D's 100% plan"]


def test_lists_use_default_sort_for_unsupported_field(client):
    for path, field in (("/notes/", "title"), ("/action-items/", "description")):
        for label in ("Zulu", "Alpha"):
            payload = {field: label}
            if field == "title":
                payload["content"] = "Planning"
            assert client.post(path, json=payload).status_code == 201

        ordered = client.get(path, params={"sort": field})
        assert ordered.status_code == 200
        assert [item[field] for item in ordered.json()] == ["Alpha", "Zulu"]

        default = client.get(path)
        unknown = client.get(path, params={"sort": "unrecognized"})
        assert default.status_code == unknown.status_code == 200
        assert unknown.json() == default.json()
        assert client.get(path, params={"limit": -1}).status_code == 422


def test_browser_requests_receive_no_cross_origin_permission(client):
    response = client.get("/notes/", headers={"Origin": "https://outside.example"})
    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers
    assert "access-control-allow-credentials" not in response.headers
