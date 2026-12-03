def create_note(client, title):
    response = client.post("/notes/", json={"title": title, "content": "Example"})
    assert response.status_code == 201
    return response.json()["id"]


def create_tag(client, name):
    response = client.post("/tags/", json={"name": name})
    assert response.status_code == 201
    return response.json()


def test_note_tags_form_a_many_to_many_relationship(client):
    first = create_note(client, "First")
    second = create_note(client, "Second")
    work = create_tag(client, " Work ")
    urgent = create_tag(client, "Urgent")

    for note_id, tag in ((first, work), (first, urgent), (second, work), (first, work)):
        assert client.put(f"/notes/{note_id}/tags/{tag['id']}").status_code == 204

    assert client.get("/tags/").json() == [urgent, work]
    assert client.get(f"/notes/{first}/tags").json() == [urgent, work]
    assert client.get(f"/notes/{second}/tags").json() == [work]

    for _ in range(2):
        assert client.delete(f"/notes/{first}/tags/{work['id']}").status_code == 204
    assert client.get(f"/notes/{first}/tags").json() == [urgent]
    assert client.get(f"/notes/{second}/tags").json() == [work]


def test_duplicate_and_invalid_tags_and_missing_resources(client):
    tag = create_tag(client, "Work")
    note_id = create_note(client, "First")
    assert client.post("/tags/", json={"name": "work"}).status_code == 409
    for name in (" ", "x" * 41):
        assert client.post("/tags/", json={"name": name}).status_code == 422
    assert client.get("/tags/").json() == [tag]
    assert client.get("/notes/999/tags").status_code == 404
    assert client.put(f"/notes/999/tags/{tag['id']}").status_code == 404
    assert client.put(f"/notes/{note_id}/tags/999").status_code == 404
    assert client.delete(f"/notes/{note_id}/tags/999").status_code == 404


def test_removing_either_parent_cleans_up_only_its_links(client):
    note_id = create_note(client, "Old")
    tag = create_tag(client, "Work")
    assert client.put(f"/notes/{note_id}/tags/{tag['id']}").status_code == 204

    assert client.delete(f"/notes/{note_id}").status_code == 204
    new_note = create_note(client, "New")
    assert client.get(f"/notes/{new_note}/tags").json() == []
    assert client.get("/tags/").json() == [tag]

    assert client.put(f"/notes/{new_note}/tags/{tag['id']}").status_code == 204
    assert client.delete(f"/tags/{tag['id']}").status_code == 204
    assert client.delete(f"/tags/{tag['id']}").status_code == 404
    assert client.get(f"/notes/{new_note}/tags").json() == []
    assert client.get(f"/notes/{new_note}").status_code == 200
