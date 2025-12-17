from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.item import Item
from app.schemas.item import ItemCreate, ItemUpdate

LOW_STOCK_THRESHOLD = 5

def create_item(db: Session, data: ItemCreate):
    existing = db.query(Item).filter(
        Item.name == data.name,
        Item.is_active == True
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Item name already exists"
        )

    item = Item(**data.dict())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def get_item(db: Session, item_id: int):
    item = db.get(Item, item_id)

    if not item or not item.is_active:
        raise HTTPException(404, "Item not found")

    return item


def update_item(db: Session, item_id: int, data: ItemUpdate):
    item = get_item(db, item_id)

    if data.name:
        name_exists = db.query(Item).filter(
            Item.name == data.name,
            Item.is_active == True,
            Item.id != item_id
        ).first()
        if name_exists:
            raise HTTPException(400, "Item name already exists")

    for field, value in data.dict(exclude_unset=True).items():
        setattr(item, field, value)

    db.commit()
    db.refresh(item)
    return item


def soft_delete_item(db: Session, item_id: int):
    item = get_item(db, item_id)
    item.is_active = False
    db.commit()

def list_items(
    db: Session,
    search: Optional[str],
    min_price: Optional[float],
    max_price: Optional[float],
    page: int,
    page_size: int
):
    query = db.query(Item).filter(Item.is_active == True)

    if search:
        query = query.filter(Item.name.ilike(f"%{search}%"))

    if min_price is not None:
        query = query.filter(Item.price >= min_price)

    if max_price is not None:
        query = query.filter(Item.price <= max_price)

    total = query.count()

    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return items, total
