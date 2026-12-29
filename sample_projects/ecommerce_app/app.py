"""Application entrypoint wiring database bootstrapping and HTTP routes."""

from database import get_connection
from routes import handle_checkout, handle_order_history


def bootstrap_app() -> dict:
    """Initialize SQLite connection and return health metadata."""
    conn = get_connection()
    conn.close()
    return {"status": "ready", "routes": [handle_checkout.__name__, handle_order_history.__name__]}


if __name__ == "__main__":
    bootstrap_app()
