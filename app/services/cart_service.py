from datetime import datetime, timezone

from bson import ObjectId

from app.config.database import database
from pymongo.errors import DuplicateKeyError

carts_collection = database["carts"]
products_collection = database["products"]

def serialize_cart(cart: dict) -> dict:
    """Converts MongoDB document into API representation."""
    items = cart.get("items", [])

    subtotal = sum(
        item["price_cent"] * item["quantity"] for item in items
    )
    
    return {
        "id": str(cart["_id"]),
        "user_id": cart["user_id"],
        "status": cart.get("status", "active"),
        "items": items,
        "subtotal_cent": subtotal,
        "created_at": cart["created_at"],
        "updated_at": cart["updated_at"]    
    }


def ensure_cart_indexes():
    carts_collection.create_index(
        "user_id",
        unique=True,
        partialFilterExpression={
            "status": "active"
        },
        name="unique_active_cart_per_user"
    )


def create_cart(user_id: str) -> dict | None:
    existing_cart = carts_collection.find_one({
        "user_id": user_id,
        "status": "active"
    })

    if existing_cart:
        return None

    now = datetime.now(timezone.utc)

    cart = {
        "user_id": user_id,
        "status": "active",
        "items": [],
        "created_at": now,
        "updated_at": now
    }

    try:
        result = carts_collection.insert_one(cart)
    except DuplicateKeyError:
        return None

    created_cart = carts_collection.find_one({
        "_id": result.inserted_id
    })

    return serialize_cart(created_cart)


def get_cart_by_user_id(user_id: str) -> dict | None:
    cart = carts_collection.find_one({
        "user_id": user_id,
        "status": "active"
    })

    if cart is None:
        return None

    return serialize_cart(cart)



def add_item(
    user_id: str,
    product_id: ObjectId,
    quantity: int
) -> dict | None:

    cart = carts_collection.find_one({
        "user_id": user_id,
        "status": "active"
    })

    if cart is None:
        return None

    product = products_collection.find_one({
        "_id": product_id
    })

    if product is None:
        return None

    now = datetime.now(timezone.utc)

    existing_item = next(
        (
            item for item in cart["items"]
            if item["product_id"] == str(product_id)
        ),
        None
    )

    if existing_item:
        carts_collection.update_one(
            {
                "_id": cart["_id"],
                "items.product_id": str(product_id)
            },
            {
                "$inc": {
                    "items.$.quantity": quantity
                },
                "$set": {
                    "updated_at": now
                }
            }
        )

    else:
        new_item = {
            "product_id": str(product_id),
            "name": product["name"],
            "price_cent": int(round(product["price"] * 100)),
            "quantity": quantity
        }

        carts_collection.update_one(
            {"_id": cart["_id"]},
            {
                "$push": {
                    "items": new_item
                },
                "$set": {
                    "updated_at": now
                }
            }
        )

    updated_cart = carts_collection.find_one({
        "_id": cart["_id"]
    })

    return serialize_cart(updated_cart)



def update_item_quantity(
    user_id: str,
    product_id: ObjectId,
    quantity: int
) -> dict | None:

    result = carts_collection.update_one(
        {
            "user_id": user_id,
            "status": "active",
            "items.product_id": str(product_id)
        },
        {
            "$set": {
                "items.$.quantity": quantity,
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    if result.matched_count == 0:
        return None

    cart = carts_collection.find_one({
        "user_id": user_id,
        "status": "active"
    })

    return serialize_cart(cart)


def remove_item(
    user_id: str,
    product_id: ObjectId
) -> dict | None:

    result = carts_collection.update_one(
        {
            "user_id": user_id,
            "status": "active",
            "items.product_id": str(product_id)
        },
        {
            "$pull": {
                "items": {
                    "product_id": str(product_id)
                }
            },
            "$set": {
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    if result.matched_count == 0:
        return None

    cart = carts_collection.find_one({
        "user_id": user_id,
        "status": "active"
    })

    return serialize_cart(cart)

