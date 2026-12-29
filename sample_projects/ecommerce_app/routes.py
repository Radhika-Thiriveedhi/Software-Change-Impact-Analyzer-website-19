"""HTTP route handlers for product checkout and order listing."""

from models import fetch_product
from services import create_order, list_recent_orders


def handle_checkout(payload: dict) -> dict:
    """Validate request payload and delegate order creation to services."""
    product = fetch_product(int(payload["product_id"]))
    if product is None:
        return {"error": "Product not found", "status": 404}
    result = create_order(
        customer_email=payload["email"],
        product=product,
        quantity=int(payload["quantity"]),
        promo_code=payload.get("promo_code", ""),
    )
    return {"status": 201, "data": result}


def handle_order_history() -> dict:
    """Return recent order summaries."""
    return {"status": 200, "orders": list_recent_orders()}
