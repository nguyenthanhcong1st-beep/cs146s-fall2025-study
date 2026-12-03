from datetime import datetime

import pytest
from sqlalchemy import insert

from backend.app.models import ActionItem, Note


@pytest.fixture()
def seeded_lists(client, db_engine):
    # Equal timestamps and duplicate labels exercise the deterministic tie-break.
    timestamp = datetime(2025, 10, 7, 12, 0)
    with db_engine.begin() as connection:
        connection.execute(
            insert(Note.__table__),
            [
                {
                    "id": note_id,
                    "title": title,
                    "content": content,
                    "created_at": timestamp,
                    "updated_at": timestamp,
                }
                for note_id, title, content in (
                    (1, "Zulu", "match"),
                    (2, "Alpha", "other"),
                    (3, "Zulu", "match"),
                    (4, "Bravo", "other"),
                )
            ],
        )
        connection.execute(
            insert(ActionItem.__table__),
            [
                {
                    "id": item_id,
                    "description": description,
                    "completed": completed,
                    "created_at": timestamp,
                    "updated_at": timestamp,
                }
                for item_id, description, completed in (
                    (1, "Zulu", True),
                    (2, "Alpha", False),
                    (3, "Zulu", True),
                    (4, "Bravo", False),
                )
            ],
        )
    return client


def item_ids(client, path, **params):
    response = client.get(path, params=params)
    assert response.status_code == 200, response.text
    return [row["id"] for row in response.json()]


@pytest.mark.parametrize(
    ("path", "label"), [("/notes/", "title"), ("/action-items/", "description")]
)
def test_pages_are_sorted_and_stable(seeded_lists, path, label):
    assert item_ids(seeded_lists, path, sort=label, limit=2) == [2, 4]
    assert item_ids(seeded_lists, path, sort=label, limit=2, skip=2) == [1, 3]
    assert item_ids(seeded_lists, path, sort=f"-{label}", limit=3) == [3, 1, 4]
    assert item_ids(seeded_lists, path, sort="-id", skip=3, limit=2) == [1]
    assert item_ids(seeded_lists, path, skip=4) == []
    assert item_ids(seeded_lists, path, limit=0) == []
    assert item_ids(seeded_lists, path, limit=200) == [4, 3, 2, 1]


@pytest.mark.parametrize("path", ["/notes/", "/action-items/"])
def test_default_and_unknown_sort_use_newest_first(seeded_lists, path):
    assert item_ids(seeded_lists, path) == [4, 3, 2, 1]
    assert item_ids(seeded_lists, path, sort="unrecognized") == [4, 3, 2, 1]
    assert item_ids(seeded_lists, path, sort="updated_at") == [1, 2, 3, 4]


@pytest.mark.parametrize("path", ["/notes/", "/action-items/"])
@pytest.mark.parametrize("query", [{"skip": -1}, {"skip": 2**63}, {"limit": -1}, {"limit": 201}])
def test_pagination_rejects_invalid_bounds(client, path, query):
    assert client.get(path, params=query).status_code == 422


def test_filters_apply_before_pagination(seeded_lists):
    assert item_ids(seeded_lists, "/notes/", q="match", sort="-title", limit=1, skip=1) == [1]
    assert item_ids(seeded_lists, "/notes/", q="alpha", sort="title") == [2]
    assert item_ids(
        seeded_lists, "/action-items/", completed=True, sort="-description", limit=1
    ) == [3]
    assert item_ids(
        seeded_lists, "/action-items/", completed=False, sort="description", skip=1
    ) == [4]
