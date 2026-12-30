# ImpactScope Architecture

ImpactScope uses a modular Python stack:

1. `scanner/` parses directories, modules, classes, functions, methods, and imports using stdlib `ast`.
2. `analyzer/` constructs directed module and function call NetworkX graphs, identifies cycles, computes Martin instability, and scores risk.
3. `comparison/` computes file-hash diffs, AST function diffs, import diffs, and downstream blast radius.
4. `services/` & `models/` persist snapshots cleanly to SQLite.
5. `routes/` renders HTML Jinja views and serves JSON APIs cleanly.

## Frontend Layer

Shared Jinja macros live in `templates/_macros.html`. Interactive Cytoscape and SVG visualizations build DOM nodes strictly via `createElement`/`createElementNS`.
