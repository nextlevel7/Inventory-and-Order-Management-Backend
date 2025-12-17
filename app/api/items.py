from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.api.deps import get_db
from app.schemas.item import ItemCreate, ItemUpdate, ItemResponse
from app.services.inventory_service import (
    create_item, get_item, update_item, soft_delete_item
)

router = APIRouter(prefix="/items", tags=["Items"])


@router.post("", response_model=ItemResponse)
def create(data: ItemCreate, db: Session = Depends(get_db)):
    return create_item(db, data)


@router.get("/{item_id}", response_model=ItemResponse)
def retrieve(item_id: int, db: Session = Depends(get_db)):
    item = get_item(db, item_id)

    if item.quantity < 5:
        item.low_stock = True

    return item


@router.patch("/{item_id}", response_model=ItemResponse)
def update(item_id: int, data: ItemUpdate, db: Session = Depends(get_db)):
    return update_item(db, item_id, data)


@router.delete("/{item_id}", status_code=204)
def delete(item_id: int, db: Session = Depends(get_db)):
    soft_delete_item(db, item_id)

