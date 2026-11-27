"""Render dependency graphs as PlantUML and readable ASCII trees."""

from __future__ import annotations

from graph import DependencyGraph


def render_plantuml(graph: DependencyGraph) -> str:
    """Return PlantUML source for all graph nodes and directed edges."""
    nodes = sorted(graph.nodes())
    aliases = {name: f"pkg{index}" for index, name in enumerate(nodes)}
    lines = ["@startuml", "left to right direction"]
    for name in nodes:
        version = graph.versions.get(name, "not expanded")
        label = f"{name}\\n{version}"
        lines.append(f'rectangle "{label}" as {aliases[name]}')
    for source in sorted(graph.edges):
        for target in sorted(graph.edges[source]):
            lines.append(f"{aliases[source]} --> {aliases[target]}")
    lines.append("@enduml")
    return "\n".join(lines)


def render_ascii(graph: DependencyGraph) -> str:
    """Return a tree view marking shared nodes and cycles explicitly."""
    if graph.root not in graph.nodes():
        return "(root filtered out)"
    lines = [graph.root]
    visited = {graph.root}
    draw_children(graph, graph.root, "", visited, lines)
    return "\n".join(lines)


def draw_children(
    graph: DependencyGraph,
    parent: str,
    prefix: str,
    visited: set[str],
    lines: list[str],
) -> None:
    """Append one tree level and recurse into unvisited child nodes."""
    dependencies = sorted(graph.edges.get(parent, []))
    for index, dependency in enumerate(dependencies):
        last = index == len(dependencies) - 1
        branch = "└── " if last else "├── "
        suffix = " (already shown)" if dependency in visited else ""
        lines.append(f"{prefix}{branch}{dependency}{suffix}")
        if dependency in visited:
            continue
        visited.add(dependency)
        child_prefix = prefix + ("    " if last else "│   ")
        draw_children(graph, dependency, child_prefix, visited, lines)
