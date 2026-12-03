from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import ActionItem
from ..schemas import ActionItemCreate, ActionItemPatch, ActionItemRead

router = APIRouter(prefix="/action-items", tags=["action_items"])


ACTION_SORT_COLUMNS = {
    "id": ActionItem.id,
    "description": ActionItem.description,
    "completed": ActionItem.completed,
    "created_at": ActionItem.created_at,
    "updated_at": ActionItem.updated_at,
}


def require_item(db: Session, record_id: int) -> ActionItem:
    item = db.get(ActionItem, record_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Action item not found")
    return item


@router.get("/", response_model=list[ActionItemRead])
def list_items(
    db: Session = Depends(get_db),
    completed: bool | None = None,
    skip: int = Query(0, ge=0, le=2**63 - 1),
    limit: int = Query(50, ge=0, le=200),
    sort: str = Query("-created_at"),
) -> list[ActionItemRead]:
    stmt = select(ActionItem)
    if completed is not None:
        stmt = stmt.where(ActionItem.completed.is_(completed))

    column = ACTION_SORT_COLUMNS.get(sort.removeprefix("-"))
    if column is None:
        stmt = stmt.order_by(ActionItem.created_at.desc(), ActionItem.id.desc())
    elif sort.startswith("-"):
        stmt = stmt.order_by(column.desc(), ActionItem.id.desc())
    else:
        stmt = stmt.order_by(column.asc(), ActionItem.id.asc())

    rows = db.execute(stmt.offset(skip).limit(limit)).scalars().all()
    return [ActionItemRead.model_validate(row) for row in rows]


@router.post("/", response_model=ActionItemRead, status_code=201)
def create_item(payload: ActionItemCreate, db: Session = Depends(get_db)) -> ActionItemRead:
    item = ActionItem(description=payload.description, completed=False)
    db.add(item)
    db.flush()
    db.refresh(item)
    return ActionItemRead.model_validate(item)


@router.put("/{item_id}/complete", response_model=ActionItemRead)
def complete_item(
    item_id: Annotated[int, Path(ge=1, le=2**63 - 1)], db: Session = Depends(get_db)
) -> ActionItemRead:
    item = require_item(db, item_id)
    item.completed = True
    db.add(item)
    db.flush()
    db.refresh(item)
    return ActionItemRead.model_validate(item)


@router.patch("/{item_id}", response_model=ActionItemRead)
def patch_item(
    item_id: Annotated[int, Path(ge=1, le=2**63 - 1)],
    payload: ActionItemPatch,
    db: Session = Depends(get_db),
) -> ActionItemRead:
    item = require_item(db, item_id)
    if payload.description is not None:
        item.description = payload.description
    if payload.completed is not None:
        item.completed = payload.completed
    db.add(item)
    db.flush()
    db.refresh(item)
    return ActionItemRead.model_validate(item)


@router.delete("/{item_id}", status_code=204, response_class=Response)
def delete_item(
    item_id: Annotated[int, Path(ge=1, le=2**63 - 1)], db: Session = Depends(get_db)
) -> None:
    db.delete(require_item(db, item_id))
    db.flush()
