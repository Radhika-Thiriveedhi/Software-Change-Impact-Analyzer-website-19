"""Tests for AST function extraction, call targets, and complexity."""

from scanner.function_extractor import extract_functions


def test_extract_functions_and_complexity():
    source = '''
def simple(x, y=1):
    """Simple helper."""
    return x + y

async def process_items(items, *args, **kwargs):
    total = 0
    for item in items:
        if item > 0 and item < 100:
            total += helper(item)
    return total
'''
    funcs = extract_functions(source)
    assert len(funcs) == 2

    assert funcs[0]["name"] == "simple"
    assert funcs[0]["parameters"] == ["x", "y"]
    assert funcs[0]["complexity"] == 1
    assert funcs[0]["docstring"] == "Simple helper."

    assert funcs[1]["name"] == "process_items"
    assert funcs[1]["is_async"] is True
    assert "*args" in funcs[1]["parameters"]
    assert "**kwargs" in funcs[1]["parameters"]
    assert "helper" in funcs[1]["calls"]
    assert funcs[1]["complexity"] >= 4
