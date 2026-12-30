"""Integration tests for project listing, creation, inspection, and deletion."""

from pathlib import Path


def test_project_list_and_sample_creation(app_factory):
    c = app_factory("prj1").test_client()
    assert c.get("/projects").status_code == 200
    assert c.get("/projects/create").status_code == 200
    resp = c.post("/projects/create", data={"mode": "sample", "sample_key": "ecommerce_app", "version_label": "v1.0"}, follow_redirects=True)
    assert resp.status_code == 200 and b"Ecommerce Backend" in resp.data
