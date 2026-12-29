"""Domain models for products and customer orders."""

from dataclasses import dataclass

from database import execute_query


@dataclass
class Product:
    id: int
    name: str
    price: float
    stock: int = 0

    def save(self) -> None:
        execute_query(
            "INSERT INTO products (id, name, price, stock) VALUES (?, ?, ?, ?)",
            (self.id, self.name, self.price, self.stock),
        )


@dataclass
class Order:
    customer_email: str
    product_id: int
    quantity: int
    total: float

    def to_dict(self) -> dict:
        return {
            "customer_email": self.customer_email,
            "product_id": self.product_id,
            "quantity": self.quantity,
            "total": self.total,
        }


def fetch_product(product_id: int) -> Product | None:
    rows = execute_query("SELECT * FROM products WHERE id = ?", (product_id,))
    if not rows:
        return None
    row = rows[0]
    return Product(id=row["id"], name=row["name"], price=row["price"], stock=row["stock"])
