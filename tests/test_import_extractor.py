"""Tests for AST import extraction."""

from scanner.import_extractor import extract_imports


def test_extract_imports_variants():
    source = """
import os
import json as j
from database import get_connection, execute_query as eq
from . import helpers
from ..core.auth import verify_token

def lazy():
    import math
"""
    imports = extract_imports(source)
    assert len(imports) == 6

    assert imports[0]["import_type"] == "import"
    assert imports[0]["module"] == "os"
    assert imports[1]["aliases"] == {"json": "j"}

    assert imports[2]["import_type"] == "from"
    assert imports[2]["module"] == "database"
    assert imports[2]["imported_names"] == ["get_connection", "execute_query"]

    assert imports[3]["import_type"] == "relative"
    assert imports[3]["level"] == 1
    assert imports[3]["imported_names"] == ["helpers"]

    assert imports[4]["import_type"] == "relative"
    assert imports[4]["level"] == 2
    assert imports[4]["module"] == "core.auth"

    assert imports[5]["scope_type"] == "function"
    assert imports[5]["module"] == "math"
