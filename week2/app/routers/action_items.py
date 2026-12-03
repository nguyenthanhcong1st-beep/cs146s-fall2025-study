from collections.abc import Callable

from fastapi import APIRouter, HTTPException

from .. import db
from ..schemas import (
    ActionItem,
    DoneRequest,
    DoneResponse,
    ExtractedItem,
    ExtractionRequest,
    ExtractionResponse,
)
from ..services.extract import (
    InvalidOllamaOutput,
    OllamaUnavailable,
    extract_action_items,
    extract_action_items_llm,
)

router = APIRouter(prefix="/action-items", tags=["action-items"])


def _extract(payload: ExtractionRequest, extractor: Callable[[str], list[str]]) -> ExtractionResponse:
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="text is required")

    items = extractor(text)
    note_id, ids = db.save_extraction(items, note_content=text if payload.save_note else None)
    return ExtractionResponse(
        note_id=note_id,
        items=[ExtractedItem(id=item_id, text=item) for item_id, item in zip(ids, items, strict=True)],
    )


@router.post("/extract")
def extract(payload: ExtractionRequest) -> ExtractionResponse:
    return _extract(payload, extract_action_items)


@router.post("/extract-llm")
def extract_llm(payload: ExtractionRequest) -> ExtractionResponse:
    try:
        return _extract(payload, extract_action_items_llm)
    except OllamaUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except InvalidOllamaOutput as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.get("")
def list_all(note_id: int | None = None) -> list[ActionItem]:
    return [
        ActionItem.model_validate({**dict(row), "done": bool(row["done"])})
        for row in db.list_action_items(note_id=note_id)
    ]


@router.post("/{action_item_id}/done")
def mark_done(action_item_id: int, payload: DoneRequest) -> DoneResponse:
    if not db.mark_action_item_done(action_item_id, payload.done):
        raise HTTPException(status_code=404, detail="action item not found")
    return DoneResponse(id=action_item_id, done=payload.done)
