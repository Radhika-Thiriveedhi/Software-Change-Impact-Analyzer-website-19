

def test_file_service_inspection_edges(app_factory):
    from services.file_service import FileService

    app = app_factory("fs1", seed_sample="ecommerce_app")
    with app.app_context():
        files = FileService.list_project_files(1)
        assert len(files) >= 5
        assert FileService.get_file_inspection(1, "database.py") is not None
        assert FileService.get_file_inspection(1, "does_not_exist.py") is None


def test_analysis_overview_missing_raises(app_factory):
    import pytest
    from services.analysis_service import AnalysisService

    app = app_factory("ovmis")
    with app.app_context():
        with pytest.raises(ValueError):
            AnalysisService.get_project_overview(9999)
