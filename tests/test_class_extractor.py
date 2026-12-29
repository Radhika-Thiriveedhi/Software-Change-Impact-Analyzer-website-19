"""Tests for AST class and method extraction."""

from scanner.class_extractor import extract_classes
from scanner.method_extractor import extract_methods


def test_extract_classes_and_methods():
    source = '''
class BaseRepo:
    pass

class OrderService(BaseRepo):
    """Handles orders."""
    def create(self, email, qty):
        return self._persist(email, qty)

    def _persist(self, email, qty):
        return True
'''
    classes = extract_classes(source)
    methods = extract_methods(source)

    assert len(classes) == 2
    order_cls = classes[1]
    assert order_cls["name"] == "OrderService"
    assert order_cls["base_classes"] == ["BaseRepo"]
    assert order_cls["method_count"] == 2
    assert order_cls["docstring"] == "Handles orders."

    qnames = [m["qualified_name"] for m in methods]
    assert "OrderService.create" in qnames
    assert "OrderService._persist" in qnames
    assert "self._persist" in methods[0]["calls"]
