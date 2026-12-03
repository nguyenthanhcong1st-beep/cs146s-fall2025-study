from backend.app.services.extract import extract_action_items


def test_extract_action_items():
    text = """
    This is a note
    - TODO: write tests
    - ACTION: review PR
    - Ship it!
    Not actionable
    """.strip()
    items = extract_action_items(text)
    assert "TODO: write tests" in items
    assert "ACTION: review PR" in items
    assert "Ship it!" in items


def test_extraction_handles_markdown_tasks_and_duplicates():
    text = """
    1. [ ] Draft release notes
    * [x] Already completed!
    + [ ] DRAFT   release notes
    2) ACTION: review merge
    - TODO:
    - [ ]
    - Ship it!
    Plain context
    """
    assert extract_action_items(text) == ["Draft release notes", "ACTION: review merge", "Ship it!"]


def test_extraction_skips_fenced_examples():
    text = "\n".join(
        [
            "````markdown",
            "- [ ] Example",
            "```",
            "TODO: still inside",
            "````",
            "~~~python",
            "ACTION: another example",
            "~~~",
            "- [ ] Actual task",
        ]
    )
    assert extract_action_items(text) == ["Actual task"]
    assert extract_action_items("```\nTODO: inside unclosed fence") == []


def test_extraction_preserves_tasks_after_inline_code():
    text = "```code```\n- [ ] Actual task"
    assert extract_action_items(text) == ["Actual task"]


def test_note_preview_is_read_only(client):
    note = client.post("/notes/", json={"title": "Plan", "content": "- [ ] Draft release notes"})
    assert note.status_code == 201
    preview_path = f"/notes/{note.json()['id']}/action-items/preview"
    response = client.get(preview_path)
    assert response.status_code == 200
    assert response.json() == ["Draft release notes"]
    assert client.get(preview_path).json() == ["Draft release notes"]
    assert client.get("/action-items/").json() == []
    assert client.get("/notes/999/action-items/preview").status_code == 404
