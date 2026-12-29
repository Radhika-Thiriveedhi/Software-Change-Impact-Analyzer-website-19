"""Route helper utilities and blueprint registry."""

from typing import Any, Optional

from flask import request

from models.project_model import ProjectModel


def resolve_project_context(explicit_project_id: Optional[int] = None) -> tuple[list[dict[str, Any]], Optional[dict[str, Any]]]:
    """Return all projects and the currently selected active project."""
    projects = ProjectModel.list_all()
    if not projects:
        return [], None

    raw_id = explicit_project_id or request.args.get("project_id", type=int) or request.form.get("project_id", type=int)
    if raw_id:
        for proj in projects:
            if int(proj["id"]) == int(raw_id):
                return projects, proj

    return projects, projects[0]
