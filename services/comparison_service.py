"""Version comparison service comparing two project snapshots or uploaded ZIPs."""

from pathlib import Path
from typing import Any

from flask import current_app

from comparison.version_comparator import compare_project_versions
from models.analysis_model import AnalysisModel
from models.change_model import ChangeModel
from models.project_model import ProjectModel
from services.analysis_service import AnalysisService
from services.project_service import ProjectService
from utils.file_handler import copy_project_tree


class ComparisonService:
    """Orchestrates side-by-side project version comparisons and built-in v1/v2 demo."""

    @staticmethod
    def compare_projects(base_project_id: int, target_project_id: int, persist: bool = True) -> dict[str, Any]:
        base_proj = ProjectModel.get_by_id(base_project_id)
        target_proj = ProjectModel.get_by_id(target_project_id)
        if not base_proj or not target_proj:
            raise ValueError("Selected baseline or target project could not be found.")

        result = compare_project_versions(base_proj["root_path"], target_proj["root_path"])

        if persist:
            analysis_id = AnalysisModel.create(
                project_id=target_project_id,
                analysis_type="version_comparison",
                target_file=f"compare:{base_project_id}->{target_project_id}",
                total_files=result["new_summary"]["file_count"],
                local_dependencies=result["new_summary"]["local_dependencies"],
                circular_count=result["new_summary"]["circular_count"],
                avg_risk_score=result["new_summary"]["avg_risk_score"],
                summary_data={
                    "base_project_id": base_project_id,
                    "target_project_id": target_project_id,
                    "stats": result["stats"],
                },
            )
            ChangeModel.save_changes(
                analysis_id=analysis_id,
                base_project_id=base_project_id,
                target_project_id=target_project_id,
                changes=result["changes"],
            )
            result["analysis_id"] = analysis_id

        result["base_project"] = base_proj
        result["target_project"] = target_proj
        return result

    @staticmethod
    def prepare_sample_comparison_pair() -> tuple[int, int]:
        """
        Ensure `ecommerce_app v1.0` and an evolved `ecommerce_app v2.0` snapshot exist
        so developers can inspect a complete version comparison in one click.
        """
        v1_id, _ = ProjectService.create_from_sample("ecommerce_app", version_label="v1.0")
        AnalysisService.run_project_analysis(v1_id)

        existing_v2 = [
            p
            for p in ProjectModel.list_all()
            if p["slug"] == "ecommerce-backend" and p["version_label"] == "v2.0"
        ]
        if existing_v2:
            v2_id = int(existing_v2[0]["id"])
            return v1_id, v2_id

        sample_src = Path(current_app.config["SAMPLE_PROJECTS_DIR"]) / "ecommerce_app"
        v2_dir = Path(current_app.config["EXTRACTED_FOLDER"]) / "sample_ecommerce_app_v2.0"
        copy_project_tree(sample_src, v2_dir)

        # Introduce realistic v2 changes: new payment.py, updated database.py, updated services.py
        (v2_dir / "payment.py").write_text(
            '''"""Payment gateway adapter introduced in v2.0."""

from database import execute_query


def charge_customer(order_id: int, amount: float, currency: str = "USD") -> dict:
    """Process a payment charge and record transaction state."""
    if amount <= 0:
        raise ValueError("Charge amount must be positive")
    execute_query("INSERT INTO payments (order_id, amount, currency) VALUES (?, ?, ?)", (order_id, amount, currency))
    return {"order_id": order_id, "status": "captured", "amount": amount, "currency": currency}


def refund_payment(transaction_id: str) -> bool:
    """Issue a full refund for a captured payment."""
    execute_query("UPDATE payments SET status = 'refunded' WHERE tx_id = ?", (transaction_id,))
    return True
''',
            encoding="utf-8",
        )

        (v2_dir / "database.py").write_text(
            '''"""Database connection and pooled query helpers (v2.0)."""

import sqlite3
from typing import Any


def get_connection(db_path: str = "ecommerce.db", timeout: float = 10.0) -> sqlite3.Connection:
    """Open a SQLite connection with configurable lock timeout."""
    conn = sqlite3.connect(db_path, timeout=timeout)
    conn.row_factory = sqlite3.Row
    return conn


def execute_query(sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
    """Run a parameterized SQL query and return row dictionaries."""
    conn = get_connection()
    try:
        cur = conn.execute(sql, params)
        conn.commit()
        return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def health_check() -> bool:
    """Verify database connectivity before serving traffic."""
    conn = get_connection()
    conn.close()
    return True
''',
            encoding="utf-8",
        )

        (v2_dir / "services.py").write_text(
            '''"""Business service layer orchestrating orders, inventory, and payments (v2.0)."""

from database import execute_query
from models import Order, Product
from payment import charge_customer
from utils import calculate_discount, format_currency


def create_order(customer_email: str, product: Product, quantity: int, promo_code: str = "") -> dict:
    """Validate stock, compute totals, charge payment, and persist an order."""
    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    unit_price = calculate_discount(product.price, promo_code)
    total = round(unit_price * quantity, 2)
    order = Order(customer_email=customer_email, product_id=product.id, quantity=quantity, total=total)
    execute_query(
        "INSERT INTO orders (email, product_id, quantity, total) VALUES (?, ?, ?, ?)",
        (order.customer_email, order.product_id, order.quantity, order.total),
    )
    payment_receipt = charge_customer(order_id=product.id, amount=total)
    return {
        "order": order.to_dict(),
        "formatted_total": format_currency(total),
        "payment": payment_receipt,
    }


def list_recent_orders(limit: int = 20) -> list[dict]:
    """Fetch recent orders ordered newest-first."""
    return execute_query("SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit,))
''',
            encoding="utf-8",
        )

        v2_id = ProjectModel.create(
            name="Ecommerce Backend",
            root_path=str(v2_dir.resolve()),
            description="Evolved v2.0 snapshot with payment.py module, connection timeout parameter, and payment integration.",
            version_label="v2.0",
            source_type="sample",
        )
        AnalysisService.run_project_analysis(v2_id)
        return v1_id, v2_id
