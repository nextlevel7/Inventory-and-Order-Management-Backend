from __future__ import annotations

from datetime import datetime
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload

from app.models.item import Item
from app.models.order import Order, OrderStatus
from app.models.order_item import OrderItem
from app.schemas.order import OrderCreate


def create_order(db: Session, data: OrderCreate) -> Order:
    if not data.items:
        raise HTTPException(status_code=400, detail="Order must contain at least one item")

    # Combine duplicates in payload (same item_id multiple times)
    item_qty: dict[int, int] = {}
    for line in data.items:
        item_qty[line.item_id] = item_qty.get(line.item_id, 0) + line.quantity

    item_ids = list(item_qty.keys())

    try:
        with db.begin():
            # Lock rows to prevent race conditions when multiple orders hit same stock.
            items = (
                db.query(Item)
                .filter(Item.id.in_(item_ids), Item.is_active == True)  # noqa: E712
                .with_for_update()
                .all()
            )

            found = {i.id: i for i in items}
            missing = [item_id for item_id in item_ids if item_id not in found]
            if missing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid item_ids: {missing}",
                )

            # Validate stock
            for item_id, qty in item_qty.items():
                item = found[item_id]
                if item.quantity < qty:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Insufficient stock for item_id={item_id}",
                    )

            order = Order(
                customer_name=data.customer_name,
                status=OrderStatus.CONFIRMED.value,
                total_amount=0.0,
                created_at=datetime.utcnow(),
            )
            db.add(order)
            db.flush()  # allocate order.id

            total_amount = 0.0
            for item_id, qty in item_qty.items():
                item = found[item_id]
                unit_price = float(item.price)
                line_total = unit_price * qty
                total_amount += line_total

                # Deduct stock
                item.quantity -= qty

                db.add(
                    OrderItem(
                        order_id=order.id,
                        item_id=item.id,
                        name=item.name,
                        unit_price=unit_price,
                        quantity=qty,
                        line_total=line_total,
                    )
                )

            order.total_amount = total_amount

        # Load items for response
        return (
            db.query(Order)
            .options(selectinload(Order.items))
            .filter(Order.id == order.id)
            .one()
        )
    except HTTPException:
        raise


def get_order(db: Session, order_id: int) -> Order:
    order = (
        db.query(Order)
        .options(selectinload(Order.items))
        .filter(Order.id == order_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


def list_orders(
    db: Session,
    customer_name: Optional[str],
    status_filter: Optional[str],
    from_date: Optional[datetime],
    to_date: Optional[datetime],
    page: int,
    page_size: int,
):
    query = db.query(Order)

    if customer_name:
        query = query.filter(Order.customer_name.ilike(f"%{customer_name}%"))

    if status_filter:
        query = query.filter(Order.status == status_filter)

    if from_date:
        query = query.filter(Order.created_at >= from_date)

    if to_date:
        query = query.filter(Order.created_at <= to_date)

    total = query.with_entities(func.count(Order.id)).scalar() or 0

    orders = (
        query.options(selectinload(Order.items))
        .order_by(Order.created_at.desc(), Order.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return orders, int(total)


def cancel_order(db: Session, order_id: int) -> Order:
    try:
        with db.begin():
            order = (
                db.query(Order)
                .options(selectinload(Order.items))
                .filter(Order.id == order_id)
                .with_for_update()
                .first()
            )
            if not order:
                raise HTTPException(status_code=404, detail="Order not found")

            if order.status == OrderStatus.CANCELLED.value:
                return order

            if order.status != OrderStatus.CONFIRMED.value:
                raise HTTPException(status_code=400, detail="Only confirmed orders can be cancelled")

            # Restock items (lock inventory rows)
            item_ids = [oi.item_id for oi in order.items]
            inventory = (
                db.query(Item)
                .filter(Item.id.in_(item_ids))
                .with_for_update()
                .all()
            )
            inv_by_id = {i.id: i for i in inventory}
            for oi in order.items:
                if oi.item_id in inv_by_id:
                    inv_by_id[oi.item_id].quantity += oi.quantity

            order.status = OrderStatus.CANCELLED.value

        return get_order(db, order_id)
    except HTTPException:
        raise



