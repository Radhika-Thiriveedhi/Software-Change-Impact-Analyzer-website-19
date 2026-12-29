"""File inspection service returning scanned source files, AST symbols, and code previews."""

from pathlib import Path
from typing import Any, Optional

from models.dependency_model import DependencyModel
from models.file_model import FileModel
from models.project_model import ProjectModel
from scanner.directory_scanner import build_directory_tree
from utils.file_handler import read_text_safe
from utils.security import resolve_safe_subpath


class FileService:
    """Provides structured file listings, directory trees, and AST metadata."""

    @staticmethod
    def list_project_files(project_id: int) -> list[dict[str, Any]]:
        return FileModel.list_by_project(project_id)

    @staticmethod
    def get_directory_tree(project_id: int) -> dict[str, Any]:
        project = ProjectModel.get_by_id(project_id)
        if not project:
            return {"name": "project", "type": "dir", "path": "", "children": []}
        files = FileModel.list_by_project(project_id)
        return build_directory_tree(project["root_path"], [f["relative_path"] for f in files])

    @staticmethod
    def get_file_inspection(project_id: int, file_path: str) -> Optional[dict[str, Any]]:
        project = ProjectModel.get_by_id(project_id)
        file_rec = FileModel.get_by_path(project_id, file_path)
        if not project or not file_rec:
            return None

        file_id = int(file_rec["id"])
        functions = FileModel.list_functions(project_id, file_id=file_id)
        classes = FileModel.list_classes(project_id, file_id=file_id)
        all_deps = DependencyModel.list_by_project(project_id)
        imports_out = [d for d in all_deps if d["source_path"] == file_path]
        imported_by = [d for d in all_deps if d["target_path"] == file_path and d["is_local"]]

        source_code = ""
        try:
            abs_file = resolve_safe_subpath(project["root_path"], file_path)
            if abs_file.exists():
                source_code = read_text_safe(abs_file)
        except ValueError:
            source_code = ""

        return {
            "project": project,
            "file": file_rec,
            "functions": functions,
            "classes": classes,
            "imports_out": imports_out,
            "imported_by": imported_by,
            "source_code": source_code,
            "source_lines": source_code.splitlines(),
        }
