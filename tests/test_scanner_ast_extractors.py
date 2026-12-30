"""Unit tests for AST complexity, method, and syntax handling extractors."""

import ast
from analyzer.complexity_analyzer import analyze_complexity
from scanner.function_extractor import compute_node_complexity
from scanner.method_extractor import extract_all_methods_from_tree

SAMPLE_SRC = """
class OrderEngine:
    def evaluate(self, items):
        total = 0
        for item in items:
            if item > 0:
                total += item
        return total
"""


def test_method_extractor_and_complexity():
    tree = ast.parse(SAMPLE_SRC)
    methods = extract_all_methods_from_tree(tree)
    assert len(methods) == 1 and methods[0]["qualified_name"] == "OrderEngine.evaluate"
    assert compute_node_complexity(tree.body[0].body[0]) >= 3


def test_file_complexity_safe():
    res = analyze_complexity([{"relative_path": "eng.py", "complexity_score": 5, "code_lines": 40, "functions": [{"complexity": 4}]}])
    assert res["max_function_complexity"] == 4 and res["by_path"]["eng.py"]["complexity_pressure"] > 0
    empty_res = analyze_complexity([])
    assert empty_res["per_file"] == [] and empty_res["avg_function_complexity"] == 1.0


def test_aliased_from_imports():
    from scanner.import_extractor import extract_imports

    res = extract_imports("from pkg.sub import item as alias_item\nimport json as js\n")
    assert len(res) == 2


def test_metadata_counts_loc():
    from scanner.file_metadata_extractor import extract_file_metadata
    from pathlib import Path

    sample = Path(__file__).resolve().parent.parent / "sample_projects" / "ecommerce_app" / "app.py"
    meta = extract_file_metadata(sample, "app.py")
    assert meta["code_lines"] > 0 and meta["file_size"] > 0


def test_project_scanner_hashes(tmp_path):
    from scanner.project_scanner import scan_project_directory

    (tmp_path / "mod.py").write_text("def hello():\n    return 1\n", encoding="utf-8")
    (tmp_path / "__pycache__").mkdir()
    (tmp_path / "__pycache__" / "mod.cpython-311.pyc").write_bytes(b"123")
    res = scan_project_directory(tmp_path)
    assert res["stats"]["file_count"] == 1 and res["files"][0]["sha256_hash"]


def test_scan_empty_dir_safe(tmp_path):
    from scanner.directory_scanner import scan_directories

    assert scan_directories(tmp_path) == []


def test_async_method_extraction():
    import ast
    from scanner.method_extractor import extract_all_methods_from_tree

    src = "class Worker:\n    async def run(self, job):\n        return await self.dispatch(job)\n"
    m = extract_all_methods_from_tree(ast.parse(src))
    assert len(m) == 1 and m[0]["qualified_name"] == "Worker.run"


def test_function_extractor_nested_call_names():
    import ast
    from scanner.function_extractor import extract_functions_from_tree

    fns = extract_functions_from_tree(ast.parse("def top():\n    return helper(1)\n"))
    assert "helper" in fns[0]["calls"]
