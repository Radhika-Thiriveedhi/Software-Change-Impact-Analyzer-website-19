"""Formatting and discount calculation utilities."""


def calculate_discount(unit_price: float, promo_code: str = "") -> float:
    """Apply promotional discount rules without mutating inputs."""
    code = promo_code.strip().upper()
    if code == "SAVE10":
        return round(unit_price * 0.9, 2)
    if code == "VIP20":
        return round(unit_price * 0.8, 2)
    return round(unit_price, 2)


def format_currency(amount: float, symbol: str = "$") -> str:
    """Format monetary values cleanly."""
    return f"{symbol}{amount:,.2f}"
