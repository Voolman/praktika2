"""CLI entry point for the Python dependency graph visualizer."""

from __future__ import annotations

import sys

from config import parse_settings, print_settings
from graph import GraphBuilder, test_graph_loader
from metadata import PyPIClient, fetch_package
from test_repository import load_adjacency


def main() -> int:
    """Parse settings, report configuration, and run available project stages."""
    try:
        settings = parse_settings()
        print_settings(settings)
        if settings.test_repo:
            loader = test_graph_loader(load_adjacency(settings.test_repo))
        else:
            client = PyPIClient(settings.repository)
            loader = lambda name, version: fetch_package(client, name, version)
        graph = GraphBuilder(
            loader, settings.max_depth, settings.exclude
        ).build(settings.package, settings.version)
        print(f"nodes={len(graph.nodes())}")
        print(f"edges={sum(len(children) for children in graph.edges.values())}")
        for package, dependencies in graph.edges.items():
            print(f"{package}: {', '.join(dependencies)}")
        return 0
    except (ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
