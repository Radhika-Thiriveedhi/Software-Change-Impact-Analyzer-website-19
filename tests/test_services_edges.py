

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


def test_student_portal_cycles_detected(app_factory):
    from services.dependency_service import DependencyService

    app = app_factory("cyc", seed_sample="student_portal")
    with app.app_context():
        cyc = DependencyService.get_circular_dependencies(1)
        assert cyc["cycle_count"] >= 1


def test_ecommerce_zero_cycles(app_factory):
    from services.dependency_service import DependencyService

    app = app_factory("ncyc", seed_sample="ecommerce_app")
    with app.app_context():
        assert DependencyService.get_circular_dependencies(1)["cycle_count"] == 0


def test_compare_missing_project_raises(app_factory):
    import pytest
    from services.comparison_service import ComparisonService

    app = app_factory("cmpmis")
    with app.app_context():
        with pytest.raises(ValueError):
            ComparisonService.compare_projects(1, 2)


def test_compare_history_missing_none(app_factory):
    from services.analysis_service import AnalysisService

    app = app_factory("hismis")
    with app.app_context():
        assert AnalysisService.compare_analysis_history(99, 100) is None

def test_regression_case_52_a(app_factory):
    from services.comparison_service import ComparisonService
    from services.project_service import ProjectService
    app = app_factory('cmpid')
    with app.app_context():
        ComparisonService.prepare_sample_comparison_pair()
        ComparisonService.prepare_sample_comparison_pair()
        assert len(ProjectService.list_projects()) == 2

def test_regression_case_52_b(app_factory):
    from services.project_service import ProjectService
    app = app_factory('delmis')
    with app.app_context():
        assert ProjectService.delete_project(9999) is False
