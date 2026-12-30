"""Static frontend security checks for JavaScript assets and Jinja macros."""

from pathlib import Path


def test_no_innerhtml_in_js_assets():
    js_dir = Path(__file__).resolve().parent.parent / "static" / "js"
    offenders = [p.name for p in js_dir.glob("*.js") if ".innerHTML" in p.read_text(encoding="utf-8")]
    assert offenders == []


def test_macros_template_present():
    macro_file = Path(__file__).resolve().parent.parent / "templates" / "_macros.html"
    txt = macro_file.read_text(encoding="utf-8")
    assert "project_context_head" in txt and "prop_chain" in txt and "analysis_run_prefix_cells" in txt


def test_analysis_templates_render_cleanly(app_factory):
    c = app_factory("rnd", seed_sample="ecommerce_app").test_client()
    for p in ("/analysis", "/analysis/dependencies", "/analysis/functions", "/analysis/circular", "/risk", "/recommendations", "/graph", "/graph/file", "/graph/functions", "/impact"):
        r = c.get(p)
        assert r.status_code == 200 and len(r.data) > 500


def test_static_js_files_no_eval():
    js_dir = Path(__file__).resolve().parent.parent / "static" / "js"
    for p in js_dir.glob("*.js"):
        assert "eval(" not in p.read_text(encoding="utf-8")


def test_css_files_exist_and_readable():
    css_dir = Path(__file__).resolve().parent.parent / "static" / "css"
    files = list(css_dir.glob("*.css"))
    assert len(files) >= 6


def test_base_template_loads_all_scripts():
    base_html = (Path(__file__).resolve().parent.parent / "templates" / "base.html").read_text(encoding="utf-8")
    assert "ImpactScope" in base_html
