def test_create_and_complete_action_item(client):
    payload = {"description": "Ship it"}
    r = client.post("/action-items/", json=payload)
    assert r.status_code == 201, r.text
    item = r.json()
    assert item["completed"] is False

    r = client.put(f"/action-items/{item['id']}/complete")
    assert r.status_code == 200
    done = r.json()
    assert done["completed"] is True

    r = client.get("/action-items/")
    assert r.status_code == 200
    items = r.json()
    assert len(items) == 1


def test_filter_items_by_completion(client):
    open_item = create_item(client, "Open")
    completed_item = create_item(client, "Done")
    assert client.put(f"/action-items/{completed_item['id']}/complete").status_code == 200

    for completed, expected_id in (("false", open_item["id"]), ("true", completed_item["id"])):
        response = client.get("/action-items/", params={"completed": completed})
        assert response.status_code == 200
        assert [item["id"] for item in response.json()] == [expected_id]

    assert len(client.get("/action-items/").json()) == 2
    assert client.get("/action-items/", params={"completed": "invalid"}).status_code == 422


def test_bulk_complete_preserves_request_order_and_supports_retries(client):
    first = create_item(client, "First")
    second = create_item(client, "Second")
    unselected = create_item(client, "Unselected")
    payload = {"ids": [second["id"], first["id"], second["id"]]}
    expected = [{**second, "completed": True}, {**first, "completed": True}]

    response = client.post("/action-items/bulk-complete", json=payload)
    assert response.status_code == 200, response.text
    assert response.json() == expected

    retry = client.post("/action-items/bulk-complete", json=payload)
    assert retry.status_code == 200, retry.text
    assert retry.json() == expected
    assert client.get("/action-items/", params={"completed": "false"}).json() == [unselected]


def test_bulk_complete_rolls_back_when_an_id_is_missing(client):
    first = create_item(client, "First")
    second = create_item(client, "Second")
    missing_id = second["id"] + 1

    response = client.post(
        "/action-items/bulk-complete", json={"ids": [first["id"], missing_id, second["id"]]}
    )

    assert response.status_code == 404, response.text
    assert str(missing_id) in response.json()["detail"]
    persisted = client.get("/action-items/").json()
    assert {item["id"]: item["completed"] for item in persisted} == {
        first["id"]: False,
        second["id"]: False,
    }


def test_bulk_complete_rejects_invalid_ids(client):
    for ids in ([], [0], [True], ["1"], [2**63], [1] * 101):
        response = client.post("/action-items/bulk-complete", json={"ids": ids})
        assert response.status_code == 422, (ids, response.text)


def create_item(client, description):
    response = client.post("/action-items/", json={"description": description})
    assert response.status_code == 201, response.text
    return response.json()
