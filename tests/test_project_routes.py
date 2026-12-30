"""Integration tests for project listing, creation, inspection, and deletion."""

from pathlib import Path


def test_project_list_and_sample_creation(app_factory):
    c = app_factory("prj1").test_client()
    assert c.get("/projects").status_code == 200
    assert c.get("/projects/create").status_code == 200
    resp = c.post("/projects/create", data={"mode": "sample", "sample_key": "ecommerce_app", "version_label": "v1.0"}, follow_redirects=True)
    assert resp.status_code == 200 and b"Ecommerce Backend" in resp.data


def test_project_details_files_and_delete(app_factory):
    c = app_factory("prj2", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    assert c.get(f"/projects/{pid}").status_code == 200
    assert c.get(f"/projects/{pid}/files").status_code == 200
    assert c.get("/projects/9999", follow_redirects=True).status_code == 200
    assert c.post(f"/projects/{pid}/delete", follow_redirects=True).status_code == 200


def test_create_project_local_path(app_factory):
    c = app_factory("locp").test_client()
    sample = str(Path(__file__).resolve().parent.parent / "sample_projects" / "ecommerce_app")
    resp = c.post("/projects/create", data={"mode": "local_path", "name": "Direct Local App", "local_path": sample, "version_label": "v1.1"}, follow_redirects=True)
    assert resp.status_code == 200 and b"Direct Local App" in resp.data


def test_reject_missing_local_path(app_factory):
    c = app_factory("locbad").test_client()
    resp = c.post("/projects/create", data={"mode": "local_path", "name": "Missing", "local_path": "Z:/does/not/exist/anywhere"}, follow_redirects=True)
    assert resp.status_code == 200 and c.get("/api/projects").get_json()["count"] == 0


def test_project_context_switcher_param(app_factory):
    c = app_factory("sw").test_client()
    c.post("/load-sample/ecommerce_app", follow_redirects=True)
    c.post("/load-sample/student_portal", follow_redirects=True)
    ids = [p["id"] for p in c.get("/api/projects").get_json()["projects"]]
    assert len(ids) == 2
    assert c.get(f"/analysis?project_id={ids[-1]}").status_code == 200


def test_missing_project_scan_graceful(app_factory):
    c = app_factory("scn404").test_client()
    r = c.post("/scan/9999/run", headers={"X-Requested-With": "XMLHttpRequest"})
    assert r.status_code == 400 and r.get_json()["status"] == "error"


def test_file_analysis_specific_module(app_factory):
    c = app_factory("fa1", seed_sample="ecommerce_app").test_client()
    pid = c.get("/api/projects").get_json()["projects"][0]["id"]
    r = c.get(f"/analysis/file?project_id={pid}&file=services.py")
    assert r.status_code == 200 and b"create_order" in r.data


def test_impact_empty_workspace_renders(app_factory):
    assert app_factory("imp0").test_client().get("/impact").status_code == 200
