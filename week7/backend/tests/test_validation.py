import pytest


@pytest.mark.parametrize(
    ("endpoint", "payload", "invalid"),
    [
        ("/notes/", {"title": "Original", "content": "Body"}, {"title": " "}),
        ("/notes/", {"title": "Original", "content": "Body"}, {"title": "x" * 201}),
        ("/action-items/", {"description": "Original"}, {"description": ""}),
        ("/action-items/", {"description": "Original"}, {"completed": "false"}),
    ],
)
def test_invalid_patch_preserves_existing_record(client, endpoint, payload, invalid):
    created = client.post(endpoint, json=payload)
    assert created.status_code == 201
    original = created.json()
    path = f"{endpoint}{original['id']}"

    for changes in (invalid, {}, {next(iter(payload)): None}):
        assert client.patch(path, json=changes).status_code == 422
    assert client.get(endpoint).json() == [original]


@pytest.mark.parametrize(
    ("endpoint", "payload", "invalid"),
    [
        (
            "/notes/",
            {"title": "  Original ", "content": " Body "},
            {"title": " ", "content": "Body"},
        ),
        ("/action-items/", {"description": "  Original "}, {"description": " "}),
    ],
)
def test_create_validation_and_delete(client, endpoint, payload, invalid):
    assert client.post(endpoint, json=invalid).status_code == 422
    created = client.post(endpoint, json=payload)
    assert created.status_code == 201
    for key, value in payload.items():
        assert created.json()[key] == value.strip()

    other = client.post(endpoint, json=payload).json()
    path = f"{endpoint}{created.json()['id']}"
    response = client.delete(path)
    assert response.status_code == 204
    assert response.content == b""
    assert client.delete(path).status_code == 404
    assert client.delete(f"{endpoint}{2**63}").status_code == 422
    assert client.get(endpoint).json() == [other]
