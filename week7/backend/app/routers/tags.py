from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response
from sqlalchemy import delete, select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Tag, note_tags
from ..schemas import TagCreate, TagRead
from .notes import require_note

router = APIRouter(prefix="/tags", tags=["tags"])
note_tags_router = APIRouter(prefix="/notes", tags=["tags"])
RecordId = Annotated[int, Path(ge=1, le=2**63 - 1)]


def require_tag(db: Session, tag_id: int) -> Tag:
    tag = db.get(Tag, tag_id)
    if tag is None:
        raise HTTPException(status_code=404, detail="Tag not found")
    return tag


@router.get("/", response_model=list[TagRead])
def list_tags(db: Session = Depends(get_db)) -> list[TagRead]:
    return [TagRead.model_validate(tag) for tag in db.scalars(select(Tag).order_by(Tag.name_key))]


@router.post("/", response_model=TagRead, status_code=201)
def create_tag(payload: TagCreate, db: Session = Depends(get_db)) -> TagRead:
    statement = (
        insert(Tag)
        .values(name=payload.name, name_key=payload.name.casefold())
        .on_conflict_do_nothing(index_elements=[Tag.name_key])
        .returning(Tag)
    )
    tag = db.scalar(statement)
    if tag is None:
        raise HTTPException(status_code=409, detail="Tag name already exists")
    return TagRead.model_validate(tag)


@router.delete("/{tag_id}", status_code=204, response_class=Response)
def delete_tag(tag_id: RecordId, db: Session = Depends(get_db)) -> None:
    db.delete(require_tag(db, tag_id))
    db.flush()


@note_tags_router.get("/{note_id}/tags", response_model=list[TagRead])
def list_note_tags(note_id: RecordId, db: Session = Depends(get_db)) -> list[TagRead]:
    return [TagRead.model_validate(tag) for tag in require_note(db, note_id).tags]


@note_tags_router.put("/{note_id}/tags/{tag_id}", status_code=204, response_class=Response)
def attach_tag(note_id: RecordId, tag_id: RecordId, db: Session = Depends(get_db)) -> None:
    require_note(db, note_id)
    require_tag(db, tag_id)
    statement = (
        insert(note_tags)
        .values(note_id=note_id, tag_id=tag_id)
        .on_conflict_do_nothing(index_elements=[note_tags.c.note_id, note_tags.c.tag_id])
    )
    try:
        db.execute(statement)
    except IntegrityError as error:
        raise HTTPException(
            status_code=409, detail="Note or tag was removed concurrently"
        ) from error


@note_tags_router.delete("/{note_id}/tags/{tag_id}", status_code=204, response_class=Response)
def detach_tag(note_id: RecordId, tag_id: RecordId, db: Session = Depends(get_db)) -> None:
    require_note(db, note_id)
    require_tag(db, tag_id)
    db.execute(
        delete(note_tags).where(note_tags.c.note_id == note_id, note_tags.c.tag_id == tag_id)
    )
