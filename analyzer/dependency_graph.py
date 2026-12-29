"""NetworkX directed dependency graph builder for Python project files."""

from typing import Any

import networkx as nx


def build_dependency_graph(
    files: list[dict[str, Any]],
    dependencies: list[dict[str, Any]],
) -> nx.DiGraph:
    """
    Build a NetworkX DiGraph where edge u -> v means file `u` imports file `v`.
    Therefore:
    - Out-degree of `u` = Fan-out (modules `u` depends on)
    - In-degree of `v` = Fan-in (modules directly depending on `v`)
    """
    graph = nx.DiGraph()

    for file_info in files:
        rel_path = file_info["relative_path"]
        graph.add_node(
            rel_path,
            file_name=file_info.get("file_name", rel_path.split("/")[-1]),
            module_name=file_info.get("module_name", ""),
            package_name=file_info.get("package_name", ""),
            code_lines=int(file_info.get("code_lines", 0)),
            line_count=int(file_info.get("line_count", 0)),
            complexity_score=int(file_info.get("complexity_score", 1)),
            function_count=len(file_info.get("functions", []))
            if isinstance(file_info.get("functions"), list)
            else int(file_info.get("function_count", 0)),
            class_count=len(file_info.get("classes", []))
            if isinstance(file_info.get("classes"), list)
            else int(file_info.get("class_count", 0)),
        )

    for dep in dependencies:
        if not dep.get("is_local") or not dep.get("is_resolved"):
            continue
        src = dep["source_path"]
        tgt = dep.get("target_path") or ""
        if not tgt or src not in graph or tgt not in graph:
            continue

        imported_names = dep.get("imported_names") or []
        line_no = int(dep.get("line_number") or 1)
        imp_type = dep.get("import_type", "import")

        if graph.has_edge(src, tgt):
            edge = graph[src][tgt]
            edge["weight"] += 1
            for name in imported_names:
                if name not in edge["imported_names"]:
                    edge["imported_names"].append(name)
            if line_no not in edge["line_numbers"]:
                edge["line_numbers"].append(line_no)
            if imp_type not in edge["import_types"]:
                edge["import_types"].append(imp_type)
        else:
            graph.add_edge(
                src,
                tgt,
                weight=1,
                imported_names=list(imported_names),
                line_numbers=[line_no],
                import_types=[imp_type],
                is_circular=bool(dep.get("is_circular", False)),
            )

    return graph
