# ImpactScope AST & Propagation Pipeline

ImpactScope scans Python source files with `ast.parse`, resolves local imports into directed NetworkX module and call graphs, detects strongly connected components / import cycles, and computes transitive reverse-dependency blast radii.

## Risk Drivers

Each module is scored across fan-in blast radius, cyclomatic complexity pressure, fan-out coupling, cycle involvement, and historical change frequency.
