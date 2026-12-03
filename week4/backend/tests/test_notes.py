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


def test_search_notes_matches_title_and_content_case_insensitively(client):
    for title, content in (
        ("Roadmap", "Set milestones"),
        ("Planning", "Review the ROADMAP"),
        ("Budget", "Review costs"),
    ):
        response = client.post("/notes/", json={"title": title, "content": content})
        assert response.status_code == 201

    response = client.get("/notes/search/", params={"q": "  roadMAP  "})

    assert response.status_code == 200
    assert {note["title"] for note in response.json()} == {"Roadmap", "Planning"}
    assert client.get("/notes/search/", params={"q": "absent"}).json() == []
    assert len(client.get("/notes/search/", params={"q": "   "}).json()) == 3


def test_search_notes_treats_sql_wildcards_as_literal_text(client):
    for title in ("100% done", "1000 done", "todo_list", "todo list"):
        response = client.post("/notes/", json={"title": title, "content": "Notes"})
        assert response.status_code == 201

    for query, expected_title in (("%", "100% done"), ("_", "todo_list")):
        response = client.get("/notes/search/", params={"q": query})
        assert response.status_code == 200
        assert [note["title"] for note in response.json()] == [expected_title]
