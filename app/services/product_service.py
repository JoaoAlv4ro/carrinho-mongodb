
from bson import ObjectId

from app.config.database import database


products_collection = database["products"]


def serialize_product(product: dict) -> dict:
    """Converts MongoDB document into API representation."""
    return {
        "id": str(product["_id"]),
        "name": product["name"],
        "description": product.get("description"),
        "price": product["price"],
        "category": product["category"],
        "specifications": product.get("specifications", {})
    }


def create_product(product_data: dict) -> dict:
    result = products_collection.insert_one(product_data)

    product = products_collection.find_one(
        {"_id": result.inserted_id}
    )

    return serialize_product(product)


def get_products() -> list[dict]:
    products = products_collection.find()

    return [
        serialize_product(product)
        for product in products
    ]


def get_product_by_id(product_id: ObjectId) -> dict | None:
    product = products_collection.find_one(
        {"_id": product_id}
    )

    if product is None:
        return None

    return serialize_product(product)


def update_product(product_id: ObjectId, update_data: dict) -> dict | None:
    result = products_collection.update_one(
        {"_id": product_id},
        {"$set": update_data}
    )

    if result.matched_count == 0:
        return None

    product = products_collection.find_one(
        {"_id": product_id}
    )

    return serialize_product(product)


def delete_product(product_id: ObjectId) -> bool:
    result = products_collection.delete_one(
        {"_id": product_id}
    )

    return result.deleted_count > 0
