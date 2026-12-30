

def test_file_service_inspection_edges(app_factory):
    from services.file_service import FileService

    app = app_factory("fs1", seed_sample="ecommerce_app")
    with app.app_context():
        files = FileService.list_project_files(1)
        assert len(files) >= 5
        assert FileService.get_file_inspection(1, "database.py") is not None
        assert FileService.get_file_inspection(1, "does_not_exist.py") is None
