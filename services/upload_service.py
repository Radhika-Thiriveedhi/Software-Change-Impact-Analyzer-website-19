"""Upload and safe ZIP extraction service for Python projects."""

import uuid
from pathlib import Path
from typing import Any

from flask import current_app
from werkzeug.datastructures import FileStorage

from models.project_model import ProjectModel
from utils.helpers import slugify
from utils.security import sanitize_filename
from utils.validators import validate_project_name, validate_zip_filename
from utils.zip_extractor import ExtractionSummary, ZipValidationError, extract_zip_safely


class UploadService:
    """Handles ZIP validation, safe extraction, and project registration."""

    @staticmethod
    def handle_zip_upload(
        uploaded_file: FileStorage,
        project_name: str,
        description: str = "",
        version_label: str = "v1.0",
    ) -> dict[str, Any]:
        """Validate, store, safely extract a ZIP archive, and create a project record."""
        if not uploaded_file or not uploaded_file.filename:
            raise ZipValidationError("No ZIP archive file was provided.")

        ok_ext, err_ext = validate_zip_filename(uploaded_file.filename)
        if not ok_ext:
            raise ZipValidationError(err_ext)

        ok_name, cleaned_name = validate_project_name(project_name or Path(uploaded_file.filename).stem)
        if not ok_name:
            raise ZipValidationError(cleaned_name)

        token = uuid.uuid4().hex[:10]
        safe_zip_name = f"{slugify(cleaned_name)}_{token}_{sanitize_filename(uploaded_file.filename)}"
        upload_path = Path(current_app.config["UPLOAD_FOLDER"]) / safe_zip_name
        upload_path.parent.mkdir(parents=True, exist_ok=True)
        uploaded_file.save(upload_path)

        extract_dir = Path(current_app.config["EXTRACTED_FOLDER"]) / f"{slugify(cleaned_name)}_{token}"
        try:
            summary: ExtractionSummary = extract_zip_safely(
                zip_path=upload_path,
                destination=extract_dir,
                max_files=current_app.config.get("MAX_EXTRACTED_FILES", 5000),
                max_uncompressed_bytes=current_app.config.get("MAX_EXTRACTED_SIZE", 120 * 1024 * 1024),
            )
        except Exception:
            if upload_path.exists():
                upload_path.unlink(missing_ok=True)
            raise

        project_id = ProjectModel.create(
            name=cleaned_name,
            root_path=str(summary.destination),
            description=description,
            version_label=version_label or "v1.0",
            source_type="zip",
        )

        return {
            "project_id": project_id,
            "extract_dir": str(summary.destination),
            "extracted_files": summary.extracted_files,
            "skipped_files": summary.skipped_files,
            "unwrapped_root": summary.unwrapped_root,
        }
