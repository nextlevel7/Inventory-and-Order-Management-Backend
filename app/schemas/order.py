from pydantic import BaseModel, Field
from typing import List
from datetime import datetime

class OrderItemCreate(BaseModel):
    item_id: int
    quantity: int = Field(..., gt=0)

class OrderCreate(BaseModel):
    customer_name: str = Field(..., min_length=2)
    items: List[OrderItemCreate]

class OrderItemResponse(BaseModel):
    item_id: int
    name: str
    unit_price: float
    quantity: int
    line_total: float

    class Config:
        from_attributes = True

class OrderResponse(BaseModel):
    id: int
    customer_name: str
    status: str
    total_amount: float
    created_at: datetime
    items: List[OrderItemResponse]

    class Config:
        from_attributes = True

class OrderListResponse(BaseModel):
    orders: List[OrderResponse]
    total: int
    page: int
    page_size: int
