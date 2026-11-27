"""CLI entry point for the Python dependency graph visualizer."""

from __future__ import annotations

import sys

from config import parse_settings, print_settings
from graph import DependencyGraph, GraphBuilder, test_graph_loader
from install_order import installation_order
from metadata import PyPIClient, fetch_package, normalize_name
from test_repository import load_adjacency
from visualization import render_ascii, render_plantuml


def main() -> int:
    """Parse settings, report configuration, and run project stages."""
    try:
        settings = parse_settings()
        print_settings(settings)
        if settings.test_repo:
            loader = test_graph_loader(load_adjacency(settings.test_repo))
            root_package = settings.package
        else:
            client = PyPIClient(settings.repository)
            loader = lambda name, version: fetch_package(client, name, version)
            root_package = normalize_name(settings.package)
        graph = GraphBuilder(
            loader, settings.max_depth, settings.exclude
        ).build(root_package, settings.version)
        if settings.output_format in {"summary", "all"}:
            print_summary(graph)
        if settings.ascii_tree:
            print("ASCII tree:")
            print(render_ascii(graph))
        if settings.output_format in {"plantuml", "all"}:
            print("PlantUML:")
            print(render_plantuml(graph))
        if settings.install_order:
            result = installation_order(graph)
            print("installation_order=" + " -> ".join(result.packages))
            for cycle in result.cycles:
                print("cycle=" + " -> ".join(cycle))
        return 0
    except (ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


def print_summary(graph: DependencyGraph) -> None:
    """Print nodes and outgoing edges for human-readable inspection."""
    print(f"nodes={len(graph.nodes())}")
    print(f"edges={sum(len(children) for children in graph.edges.values())}")
    for package, dependencies in graph.edges.items():
        print(f"{package}: {', '.join(dependencies)}")


if __name__ == "__main__":
    raise SystemExit(main())
