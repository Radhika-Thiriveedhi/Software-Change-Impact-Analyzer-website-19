"""Project management service coordinating DB records, sample import, and cleanup."""

from pathlib import Path
from typing import Any, Optional

from flask import current_app

from models.project_model import ProjectModel
from utils.file_handler import copy_project_tree, remove_directory_safe
from utils.helpers import slugify


class ProjectService:
    """Business logic for creating, listing, inspecting, and deleting projects."""

    @staticmethod
    def list_projects() -> list[dict[str, Any]]:
        return ProjectModel.list_all()

    @staticmethod
    def get_project(project_id: int) -> Optional[dict[str, Any]]:
        return ProjectModel.get_by_id(project_id)

    @staticmethod
    def create_project(
        name: str,
        root_path: str | Path,
        description: str = "",
        version_label: str = "v1.0",
        source_type: str = "zip",
    ) -> int:
        return ProjectModel.create(
            name=name,
            root_path=str(Path(root_path).resolve()),
            description=description,
            version_label=version_label,
            source_type=source_type,
        )

    @staticmethod
    def create_from_sample(sample_key: str, version_label: str = "v1.0") -> tuple[int, Path]:
        """Copy one of the built-in sample Python projects into extracted_projects and register it."""
        sample_dir = Path(current_app.config["SAMPLE_PROJECTS_DIR"]) / sample_key
        if not sample_dir.exists() or not sample_dir.is_dir():
            raise FileNotFoundError(f"Sample project '{sample_key}' was not found.")

        display_names = {
            "ecommerce_app": "Ecommerce Backend",
            "student_portal": "Student Portal",
        }
        descriptions = {
            "ecommerce_app": "Layered Python e-commerce application demonstrating database -> models/services -> routes/app dependency chains.",
            "student_portal": "Academic portal service demonstrating multi-module dependencies and circular import detection.",
        }

        existing = [
            p
            for p in ProjectModel.list_all()
            if p["slug"] == slugify(display_names.get(sample_key, sample_key))
            and p["version_label"] == version_label
        ]
        if existing:
            return int(existing[0]["id"]), Path(existing[0]["root_path"])

        dest_dir = Path(current_app.config["EXTRACTED_FOLDER"]) / f"sample_{sample_key}_{version_label}"
        copy_project_tree(sample_dir, dest_dir)
        project_id = ProjectModel.create(
            name=display_names.get(sample_key, sample_key.replace("_", " ").title()),
            root_path=str(dest_dir.resolve()),
            description=descriptions.get(sample_key, f"Built-in sample project ({sample_key})."),
            version_label=version_label,
            source_type="sample",
        )
        return project_id, dest_dir

    @staticmethod
    def delete_project(project_id: int) -> bool:
        project = ProjectModel.get_by_id(project_id)
        if not project:
            return False
        root = Path(project["root_path"])
        extracted_base = Path(current_app.config["EXTRACTED_FOLDER"]).resolve()
        try:
            root.resolve().relative_to(extracted_base)
            remove_directory_safe(root)
        except ValueError:
            pass
        return ProjectModel.delete(project_id)
