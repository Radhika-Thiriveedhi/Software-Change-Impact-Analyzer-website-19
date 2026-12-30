"""Integration tests for analysis overview, imports, functions, file AST, and circular views."""


def test_analysis_routes_seeded(app_factory):
    c = app_factory("ana1", seed_sample="student_portal").test_client()
    for path in ("/analysis", "/analysis/dependencies", "/analysis/functions", "/analysis/file", "/analysis/circular", "/risk", "/recommendations"):
        assert c.get(path).status_code == 200
