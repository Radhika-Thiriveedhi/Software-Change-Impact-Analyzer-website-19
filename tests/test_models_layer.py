"""Unit tests for SQLite persistence models."""

from models.analysis_model import AnalysisModel
from models.file_model import FileModel
from models.project_model import ProjectModel
from models.report_model import ReportModel


def test_models_roundtrip(app_factory):
    app = app_factory("mod", seed_sample="ecommerce_app")
    with app.app_context():
        projects = ProjectModel.list_all()
        assert len(projects) == 1
        pid = projects[0]["id"]
        assert len(FileModel.list_functions(pid)) >= 5
        assert len(AnalysisModel.list_history(pid, limit=10)) == 1
        assert ReportModel.list_all(pid) == []


def test_project_model_missing(app_factory):
    app = app_factory("mod2")
    with app.app_context():
        assert ProjectModel.get_by_id(9999) is None
        assert AnalysisModel.list_history() == []


def test_dependency_and_impact_models(app_factory):
    from models.dependency_model import DependencyModel
    from models.impact_model import ImpactModel
    from services.impact_service import ImpactService

    app = app_factory("depimp", seed_sample="ecommerce_app")
    with app.app_context():
        assert len(DependencyModel.list_by_project(1)) >= 4
        ImpactService.simulate_impact(1, ["database.py"], persist=True)
        assert len(ImpactModel.list_by_project(1)) >= 3


def test_file_model_single_file_funcs(app_factory):
    from models.file_model import FileModel

    app = app_factory("fm1", seed_sample="ecommerce_app")
    with app.app_context():
        f = FileModel.get_by_path(1, "database.py")
        assert f is not None and len(FileModel.list_functions(1, file_id=f["id"])) >= 1


def test_file_model_classes_student_portal(app_factory):
    from models.file_model import FileModel

    app = app_factory("cls1", seed_sample="ecommerce_app")
    with app.app_context():
        cls = FileModel.list_classes(1)
        assert len(cls) >= 1 and all("base_classes" in c for c in cls)


def test_analysis_model_latest_and_risk(app_factory):
    from models.analysis_model import AnalysisModel

    app = app_factory("anm1", seed_sample="ecommerce_app")
    with app.app_context():
        assert AnalysisModel.get_latest_for_project(1) is not None
        assert len(AnalysisModel.list_risk_by_project(1)) >= 5
