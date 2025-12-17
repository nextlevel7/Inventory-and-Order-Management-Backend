from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.api.deps import get_db
from app.schemas.item import ItemCreate, ItemListResponse, ItemUpdate, ItemResponse
from app.services.inventory_service import (
    create_item, get_item, list_items, soft_delete_item, update_item
)

router = APIRouter(prefix="/items", tags=["Items"])


@router.post("", response_model=ItemResponse)
def create(data: ItemCreate, db: Session = Depends(get_db)):
    return create_item(db, data)

@router.get("", response_model=ItemListResponse)
def list(
    db: Session = Depends(get_db),
    search: Optional[str] = Query(default=None),
    min_price: Optional[float] = Query(default=None, ge=0),
    max_price: Optional[float] = Query(default=None, ge=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
):
    items, total = list_items(
        db=db,
        search=search,
        min_price=min_price,
        max_price=max_price,
        page=page,
        page_size=page_size,
    )
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/{item_id}", response_model=ItemResponse)
def retrieve(item_id: int, db: Session = Depends(get_db)):
    item = get_item(db, item_id)

    if item.quantity < 5:
        item.low_stock = True

    return item


@router.patch("/{item_id}", response_model=ItemResponse)
def update(item_id: int, data: ItemUpdate, db: Session = Depends(get_db)):
    return update_item(db, item_id, data)

@router.put("/{item_id}", response_model=ItemResponse)
def replace(item_id: int, data: ItemUpdate, db: Session = Depends(get_db)):
    return update_item(db, item_id, data)


@router.delete("/{item_id}", status_code=204)
def delete(item_id: int, db: Session = Depends(get_db)):
    soft_delete_item(db, item_id)

