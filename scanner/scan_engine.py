"""High-level scan engine interface invoked by application services."""

from pathlib import Path
from typing import Any

from scanner.project_scanner import scan_project_directory


class ScanEngine:
    """Orchestrates directory scanning, AST extraction, and metadata aggregation."""

    def run_scan(self, root_dir: Path | str) -> dict[str, Any]:
        """Run a full non-executing static scan of a Python project folder."""
        return scan_project_directory(root_dir)
