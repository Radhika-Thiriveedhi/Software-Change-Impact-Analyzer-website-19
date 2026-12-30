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
