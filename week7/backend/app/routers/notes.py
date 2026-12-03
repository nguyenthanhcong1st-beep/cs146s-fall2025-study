from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Note
from ..schemas import NoteCreate, NotePatch, NoteRead
from ..services.extract import extract_action_items

router = APIRouter(prefix="/notes", tags=["notes"])


NOTE_SORT_COLUMNS = {
    "id": Note.id,
    "title": Note.title,
    "content": Note.content,
    "created_at": Note.created_at,
    "updated_at": Note.updated_at,
}


def require_note(db: Session, record_id: int) -> Note:
    note = db.get(Note, record_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@router.get("/", response_model=list[NoteRead])
def list_notes(
    db: Session = Depends(get_db),
    q: str | None = None,
    skip: int = Query(0, ge=0, le=2**63 - 1),
    limit: int = Query(50, ge=0, le=200),
    sort: str = Query("-created_at", description="Sort by field, prefix with - for desc"),
) -> list[NoteRead]:
    stmt = select(Note)
    if q:
        stmt = stmt.where((Note.title.contains(q)) | (Note.content.contains(q)))

    column = NOTE_SORT_COLUMNS.get(sort.removeprefix("-"))
    if column is None:
        stmt = stmt.order_by(Note.created_at.desc(), Note.id.desc())
    elif sort.startswith("-"):
        stmt = stmt.order_by(column.desc(), Note.id.desc())
    else:
        stmt = stmt.order_by(column.asc(), Note.id.asc())

    rows = db.execute(stmt.offset(skip).limit(limit)).scalars().all()
    return [NoteRead.model_validate(row) for row in rows]


@router.post("/", response_model=NoteRead, status_code=201)
def create_note(payload: NoteCreate, db: Session = Depends(get_db)) -> NoteRead:
    note = Note(title=payload.title, content=payload.content)
    db.add(note)
    db.flush()
    db.refresh(note)
    return NoteRead.model_validate(note)


@router.patch("/{note_id}", response_model=NoteRead)
def patch_note(
    note_id: Annotated[int, Path(ge=1, le=2**63 - 1)],
    payload: NotePatch,
    db: Session = Depends(get_db),
) -> NoteRead:
    note = require_note(db, note_id)
    if payload.title is not None:
        note.title = payload.title
    if payload.content is not None:
        note.content = payload.content
    db.add(note)
    db.flush()
    db.refresh(note)
    return NoteRead.model_validate(note)


@router.get("/{note_id}", response_model=NoteRead)
def get_note(
    note_id: Annotated[int, Path(ge=1, le=2**63 - 1)], db: Session = Depends(get_db)
) -> NoteRead:
    note = require_note(db, note_id)
    return NoteRead.model_validate(note)


@router.delete("/{note_id}", status_code=204, response_class=Response)
def delete_note(
    note_id: Annotated[int, Path(ge=1, le=2**63 - 1)], db: Session = Depends(get_db)
) -> None:
    db.delete(require_note(db, note_id))
    db.flush()


@router.get("/{note_id}/action-items/preview", response_model=list[str])
def preview_action_items(
    note_id: Annotated[int, Path(ge=1, le=2**63 - 1)], db: Session = Depends(get_db)
) -> list[str]:
    return extract_action_items(require_note(db, note_id).content)
