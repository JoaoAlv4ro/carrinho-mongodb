
from bson import ObjectId
from bson.errors import InvalidId

from fastapi import APIRouter, HTTPException, status

from app.models.cart import (
    CartCreate,
    CartItemAdd,
    CartItemUpdate,
    CartResponse
)

from app.services import cart_service


router = APIRouter(
    prefix="/carts",
    tags=["Carts"]
)


def parse_product_id(product_id: str) -> ObjectId:
    try:
        return ObjectId(product_id)
    except InvalidId:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid product ID"
        )


@router.post(
    "/",
    response_model=CartResponse,
    status_code=status.HTTP_201_CREATED
)
def create_cart(cart: CartCreate):
    result = cart_service.create_cart(cart.user_id)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already has an active cart"
        )

    return result


@router.get(
    "/{user_id}",
    response_model=CartResponse
)
def get_cart(user_id: str):
    cart = cart_service.get_cart_by_user_id(user_id)

    if cart is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active cart not found"
        )

    return cart


@router.post(
    "/{user_id}/items",
    response_model=CartResponse
)
def add_item(user_id: str, item: CartItemAdd):
    product_id = parse_product_id(item.product_id)

    cart = cart_service.add_item(
        user_id,
        product_id,
        item.quantity
    )

    if cart is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart or product not found"
        )

    return cart


@router.patch(
    "/{user_id}/items/{product_id}",
    response_model=CartResponse
)
def update_item(
    user_id: str,
    product_id: str,
    item: CartItemUpdate
):
    object_id = parse_product_id(product_id)

    cart = cart_service.update_item_quantity(
        user_id,
        object_id,
        item.quantity
    )

    if cart is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart or item not found"
        )

    return cart


@router.delete(
    "/{user_id}/items/{product_id}",
    response_model=CartResponse
)
def remove_item(user_id: str, product_id: str):
    object_id = parse_product_id(product_id)

    cart = cart_service.remove_item(
        user_id,
        object_id
    )

    if cart is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart or item not found"
        )

    return cart
