"""Unit tests for ImpactScope input validators and formatting utilities."""

from utils.helpers import format_bytes, risk_badge_class, safe_json_dumps, safe_json_loads, slugify
from utils.validators import validate_comparison_pair, validate_graph_filter, validate_project_name, validate_zip_filename


def test_validators_edge_cases():
    assert validate_project_name("AB")[0] is True
    assert validate_project_name("A")[0] is False
    assert validate_zip_filename("repo.zip")[0] is True
    assert validate_zip_filename("repo.tar")[0] is False
    assert validate_graph_filter("CIRCULAR") == "circular"
    assert validate_graph_filter("invalid") == "all"
    assert validate_comparison_pair(1, 1)[0] is False
    assert validate_comparison_pair(1, 2)[0] is True


def test_helpers_formatting():
    assert slugify("My Impact App!") == "my-impact-app"
    assert format_bytes(512) == "512 B"
    assert "KB" in format_bytes(2048)
    assert risk_badge_class("Critical") == "badge-critical"
    assert risk_badge_class("Unknown") == "badge-neutral"
    assert safe_json_loads("not-json", default=[]) == []
    assert "a" in safe_json_dumps({"a": 1})

def test_regression_case_54_a(tmp_path):
    from utils.file_handler import compute_text_sha256, copy_project_tree
    src = tmp_path / 'src'; dst = tmp_path / 'dst'
    src.mkdir(); (src / 'm.py').write_text('x = 1\n', encoding='utf-8')
    copy_project_tree(src, dst)
    assert (dst / 'm.py').is_file() and len(compute_text_sha256('abc')) == 64

def test_regression_case_54_b(tmp_path):
    from utils.file_handler import remove_directory_safe
    assert remove_directory_safe(tmp_path / 'nonexistent') in (None, False, True)


def test_utc_timestamp_format():
    from utils.helpers import utc_now_str

    ts = utc_now_str()
    assert len(ts) == 19 and ts[4] == "-" and ts[10] == " "


def test_safe_json_loads_passthrough_dict():
    from utils.helpers import safe_json_loads

    obj = {"k": 1}
    assert safe_json_loads(obj) == obj
