from datetime import datetime, timezone

from pydantic import BaseModel, Field

class CartItem(BaseModel):
    product_id: str
    name: str
    price_cent: int
    quantity: int = Field(gt=0)


class CartCreate(BaseModel):
    user_id: str = Field(min_length=1)


class CartItemAdd(BaseModel):
    product_id: str
    quantity: int = Field(default=1,gt=0)


class CartItemUpdate(BaseModel):
    quantity: int = Field(gt=0)

class CartResponse(BaseModel):
    id: str
    user_id: str
    status: str
    items: list[CartItem]
    subtotal_cent: int
    created_at: datetime
    updated_at: datetime