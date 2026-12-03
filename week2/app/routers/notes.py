from fastapi import APIRouter, HTTPException

from .. import db
from ..schemas import Note, NoteRequest

router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("")
def create_note(payload: NoteRequest) -> Note:
    content = payload.content.strip()
    if not content:
        raise HTTPException(status_code=400, detail="content is required")
    return Note.model_validate(dict(db.insert_note(content)))


@router.get("")
def list_notes() -> list[Note]:
    return [Note.model_validate(dict(row)) for row in db.list_notes()]


@router.get("/{note_id}")
def get_single_note(note_id: int) -> Note:
    row = db.get_note(note_id)
    if row is None:
        raise HTTPException(status_code=404, detail="note not found")
    return Note.model_validate(dict(row))
