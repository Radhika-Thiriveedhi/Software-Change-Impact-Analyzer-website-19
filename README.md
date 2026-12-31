# ImpactScope — Software Change Impact Analyzer

**ImpactScope** is a Python & Flask static code analysis platform that parses Python projects via AST (without executing uploaded code), resolves local and relative module imports, builds interactive NetworkX + Cytoscape.js dependency graphs, calculates direct and transitive change impact, detects circular imports, compares project versions, scores architectural risk, and exports ReportLab PDF reports.

## Key Capabilities

- **Safe ZIP Upload & Extraction**: Validates archives, blocks Zip-Slip path traversal and symlinks, unwraps single-root wrapper folders, and skips `venv`, `.git`, `__pycache__`, and `node_modules`.
- **Non-Executing Python AST Scanner**: Extracts modules, classes, functions, methods, call sites, parameters, LOC metrics, and cyclomatic complexity using Python's `ast` module.
- **Module Resolution & Dependency Graph**: Resolves absolute, package `__init__.py`, and relative imports (`from . import x`, `from ..pkg import y`) into a directed NetworkX graph visualized interactively via Cytoscape.js.
- **Direct, Indirect & Function-Level Impact Analysis**: Identifies direct dependents (1 hop), transitive downstream impact (2+ hops), propagation paths, and caller functions referencing modified targets.
- **Circular Dependency Detection**: Finds self-imports, 2-module mutual cycles, and multi-module circular import chains with concrete remediation guidance.
- **Version-to-Version Comparison**: Compares baseline and target Python project versions to reveal added/deleted/modified files, line diffs, AST function signature diffs, import diffs, and downstream affected files.
- **Deterministic Risk Scoring & Hotspots**: Ranks high-risk hub modules using fan-in reach, fan-out coupling, AST complexity, cycle involvement, and historical change frequency.
- **Reports & History**: Stores analysis runs in SQLite (`instance/impactscope.db`), compares historical runs over time, and exports ReportLab PDF reports, Pandas CSV matrices, and JSON graphs.

## Technology Stack

- **Backend & Analysis**: Python 3.11+, Flask, Python `ast`, NetworkX, Pandas, ReportLab
- **Database**: SQLite (`database/schema.sql`, `database/db.py`)
- **Frontend**: Jinja2 HTML, CSS (Warm Editorial Stone / Terracotta / Forest Sage palette), Bootstrap 5, JavaScript, Cytoscape.js
- **Testing**: Pytest

## Quick Start

```bash
cd ImpactScope
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5050` in your browser. You can immediately click **Scan Ecommerce App**, **Scan Student Portal**, or **Run Ecommerce v1 vs v2 Comparison** from the Overview page, or upload your own Python project `.zip`.

## Running Tests

```bash
pytest
```

## Automated QA & CI

GitHub Actions runs `scripts/check_quality.py`, `scripts/verify_platform.py`, and `pytest -q` on every commit and PR.

## Analytics Modules

- `GET /api/analytics/blast-radius` — Severity-weighted containment & blast-radius analytics.
- `GET /api/analytics/regression-priority` — Regression suite prioritization & Grade A/B/C rollups.

See `docs/CONTRIBUTORS.md` for module ownership across contributors.

**Release Status:** `v1.0.0 Verified` across static quality checks, isolated smoke checks, and pytest suite.
