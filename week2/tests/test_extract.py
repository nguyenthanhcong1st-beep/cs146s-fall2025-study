import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from ollama import ResponseError

from ..app.services import extract


def test_extract_bullets_and_checkboxes():
    text = """
    Notes from meeting:
    - [ ] Set up database
    * implement API extract endpoint
    1. Write tests
    Some narrative sentence.
    """.strip()

    items = extract.extract_action_items(text)
    assert "Set up database" in items
    assert "implement API extract endpoint" in items
    assert "Write tests" in items


@pytest.fixture
def ollama_client(monkeypatch):
    client = Mock()
    monkeypatch.setattr(extract, "_ollama_client", lambda _host: client)
    return client


@pytest.mark.parametrize(
    ("notes", "model_items", "expected"),
    [
        (
            "- [ ] Set up database\n- [x] Send invite\n* Write tests",
            ["  Set up database  ", "Write tests", "SET UP DATABASE", ""],
            ["Set up database", "Write tests"],
        ),
        (
            "TODO: Lan to update docs by Friday.\nNEXT: Minh to run tests.",
            ["Lan to update docs by Friday", "Minh to run tests"],
            ["Lan to update docs by Friday", "Minh to run tests"],
        ),
        ("The meeting ended at noon.", [], []),
    ],
)
def test_llm_extracts_ordered_items(
    monkeypatch, ollama_client, notes, model_items, expected
):
    # Only the Ollama call is mocked. The prompt, JSON validation, and cleanup all run.
    monkeypatch.setenv("CS146S_OLLAMA_MODEL", "unit-test-model")
    ollama_client.chat.return_value = SimpleNamespace(
        message=SimpleNamespace(content=json.dumps(model_items))
    )

    assert extract.extract_action_items_llm(notes) == expected
    ollama_client.chat.assert_called_once()
    call = ollama_client.chat.call_args.kwargs
    assert call["model"] == "unit-test-model"
    assert call["messages"][-1] == {"role": "user", "content": notes}
    assert call["format"]["type"] == "array"
    assert call["format"]["items"]["type"] == "string"


@pytest.mark.parametrize("notes", ["", "  \r\n  "])
def test_llm_skips_blank_input(notes, ollama_client):
    assert extract.extract_action_items_llm(notes) == []
    ollama_client.chat.assert_not_called()


@pytest.mark.parametrize("payload", ['{"items": ["A"]}', '[1]', 'not JSON'])
def test_llm_rejects_invalid_output(payload, ollama_client):
    ollama_client.chat.return_value = SimpleNamespace(message=SimpleNamespace(content=payload))
    with pytest.raises(extract.InvalidOllamaOutput, match="valid list"):
        extract.extract_action_items_llm("Write tests.")


def test_llm_reports_missing_model(ollama_client):
    ollama_client.chat.side_effect = ResponseError("model not found", status_code=404)
    with pytest.raises(extract.OllamaUnavailable, match="Pull it"):
        extract.extract_action_items_llm("Write tests.")
