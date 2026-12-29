"""Business services orchestrating inventory lookup and order creation."""

from database import execute_query
from models import Order, Product
from utils import calculate_discount, format_currency


def create_order(customer_email: str, product: Product, quantity: int, promo_code: str = "") -> dict:
    """Validate quantity, calculate discounted total, and store the order."""
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    unit_price = calculate_discount(product.price, promo_code)
    total = round(unit_price * quantity, 2)
    order = Order(customer_email=customer_email, product_id=product.id, quantity=quantity, total=total)
    execute_query(
        "INSERT INTO orders (email, product_id, quantity, total) VALUES (?, ?, ?, ?)",
        (order.customer_email, order.product_id, order.quantity, order.total),
    )
    return {
        "order": order.to_dict(),
        "formatted_total": format_currency(total),
    }


def list_recent_orders(limit: int = 20) -> list[dict]:
    """Return recent persisted orders."""
    return execute_query("SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit,))
