from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import ActionItem
from ..schemas import ActionItemCreate, ActionItemRead, BulkCompleteRequest

router = APIRouter(prefix="/action-items", tags=["action_items"])


@router.get("/", response_model=list[ActionItemRead])
def list_items(
    completed: bool | None = None, db: Session = Depends(get_db)
) -> list[ActionItemRead]:
    statement = select(ActionItem)
    if completed is not None:
        statement = statement.where(ActionItem.completed.is_(completed))
    rows = db.scalars(statement).all()
    return [ActionItemRead.model_validate(row) for row in rows]


@router.post("/", response_model=ActionItemRead, status_code=201)
def create_item(payload: ActionItemCreate, db: Session = Depends(get_db)) -> ActionItemRead:
    item = ActionItem(description=payload.description, completed=False)
    db.add(item)
    db.flush()
    db.refresh(item)
    return ActionItemRead.model_validate(item)


@router.post("/bulk-complete", response_model=list[ActionItemRead])
def bulk_complete_items(
    payload: BulkCompleteRequest, db: Session = Depends(get_db)
) -> list[ActionItemRead]:
    ids = list(dict.fromkeys(payload.ids))
    statement = (
        update(ActionItem)
        .where(ActionItem.id.in_(ids))
        .values(completed=True)
        .returning(ActionItem)
    )
    items_by_id = {item.id: item for item in db.scalars(statement)}
    missing_ids = [str(item_id) for item_id in ids if item_id not in items_by_id]
    if missing_ids:
        # The database dependency rolls back the update when this request fails.
        raise HTTPException(
            status_code=404, detail=f"Action items not found: {', '.join(missing_ids)}"
        )
    return [ActionItemRead.model_validate(items_by_id[item_id]) for item_id in ids]


@router.put("/{item_id}/complete", response_model=ActionItemRead)
def complete_item(item_id: int, db: Session = Depends(get_db)) -> ActionItemRead:
    item = db.get(ActionItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Action item not found")
    item.completed = True
    db.add(item)
    db.flush()
    db.refresh(item)
    return ActionItemRead.model_validate(item)
