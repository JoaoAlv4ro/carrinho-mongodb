
from bson import ObjectId
from bson.errors import InvalidId

from fastapi import APIRouter, HTTPException, status

from app.models.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)

from app.services import product_service


router = APIRouter(
    prefix="/products",
    tags=["Products"]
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
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(product: ProductCreate):
    return product_service.create_product(
        product.model_dump()
    )


@router.get(
    "/",
    response_model=list[ProductResponse]
)
def get_products():
    return product_service.get_products()


@router.get(
    "/{product_id}",
    response_model=ProductResponse
)
def get_product(product_id: str):
    object_id = parse_product_id(product_id)

    product = product_service.get_product_by_id(object_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    return product


@router.patch(
    "/{product_id}",
    response_model=ProductResponse
)
def update_product(product_id: str, product: ProductUpdate):
    object_id = parse_product_id(product_id)

    update_data = product.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update"
        )

    updated_product = product_service.update_product(
        object_id,
        update_data
    )

    if updated_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    return updated_product


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_product(product_id: str):
    object_id = parse_product_id(product_id)

    deleted = product_service.delete_product(object_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
