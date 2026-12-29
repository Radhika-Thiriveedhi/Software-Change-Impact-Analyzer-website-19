"""Application-wide constants for ImpactScope."""

import sys

EXCLUDED_DIRS = frozenset({
    "__pycache__",
    ".git",
    ".hg",
    ".svn",
    ".idea",
    ".vscode",
    "venv",
    ".venv",
    "env",
    ".env",
    "virtualenv",
    "node_modules",
    "site-packages",
    "dist",
    "build",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".tox",
    ".nox",
    "htmlcov",
    "eggs",
    ".eggs",
})

EXCLUDED_SUFFIXES = (".pyc", ".pyo", ".pyd", ".so", ".dll", ".exe", ".egg-info")

PYTHON_EXTENSIONS = frozenset({".py"})

STDLIB_MODULES = frozenset(getattr(sys, "stdlib_module_names", set())) | frozenset({
    "builtins",
    "typing",
    "pathlib",
    "os",
    "sys",
    "json",
    "math",
    "re",
    "datetime",
    "collections",
    "itertools",
    "functools",
    "logging",
    "sqlite3",
    "ast",
    "difflib",
    "hashlib",
    "uuid",
    "io",
    "zipfile",
    "shutil",
    "tempfile",
    "unittest",
})

RISK_LEVELS = (
    (75.0, "Critical"),
    (50.0, "High"),
    (25.0, "Medium"),
    (0.0, "Low"),
)

RISK_WEIGHTS = {
    "fan_in": 0.34,
    "complexity": 0.22,
    "fan_out": 0.16,
    "circular": 0.18,
    "change_frequency": 0.10,
}

IMPACT_DIRECT = "direct"
IMPACT_INDIRECT = "indirect"
IMPACT_SELF = "modified"

SUPPORTED_GRAPH_FILTERS = ("all", "direct", "indirect", "circular", "local_only", "module")
