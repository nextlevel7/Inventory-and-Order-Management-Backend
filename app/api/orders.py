from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.order import OrderCreate, OrderListResponse, OrderResponse
from app.services.order_service import cancel_order, create_order, get_order, list_orders


router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("", response_model=OrderResponse)
def create(data: OrderCreate, db: Session = Depends(get_db)):
    return create_order(db, data)


@router.get("/{order_id}", response_model=OrderResponse)
def retrieve(order_id: int, db: Session = Depends(get_db)):
    return get_order(db, order_id)


@router.get("", response_model=OrderListResponse)
def list(
    db: Session = Depends(get_db),
    customer_name: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    from_date: Optional[datetime] = Query(default=None),
    to_date: Optional[datetime] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
):
    orders, total = list_orders(
        db=db,
        customer_name=customer_name,
        status_filter=status,
        from_date=from_date,
        to_date=to_date,
        page=page,
        page_size=page_size,
    )
    return {"orders": orders, "total": total, "page": page, "page_size": page_size}


@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel(order_id: int, db: Session = Depends(get_db)):
    return cancel_order(db, order_id)



