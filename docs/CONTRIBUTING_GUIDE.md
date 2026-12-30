# Contributing Guide

1. Reuse existing AST, graph, and Jinja macros in `templates/_macros.html`.
2. Never use `.innerHTML` or dynamic `eval()`.
3. Verify changes with `check_quality.py`, `verify_platform.py`, and `pytest -q`.
