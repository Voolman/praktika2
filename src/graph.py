"""Dependency graph traversal with recursive breadth-first processing."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Callable

from metadata import Dependency, PackageMetadata, normalize_name


@dataclass
class DependencyGraph:
    """Store directed dependency edges and resolved package versions."""

    root: str
    edges: dict[str, list[str]] = field(default_factory=dict)
    versions: dict[str, str] = field(default_factory=dict)

    def add_package(
        self, package: str, version: str, dependencies: list[str]
    ) -> None:
        """Insert or replace one package and its direct dependency edges."""
        self.edges[package] = dependencies
        self.versions[package] = version

    def nodes(self) -> set[str]:
        """Return nodes, including targets without expanded metadata."""
        result = set(self.edges)
        for children in self.edges.values():
            result.update(children)
        return result


MetadataLoader = Callable[[str, str], PackageMetadata]


class GraphBuilder:
    """Build a dependency graph breadth-first using recursive queue draining."""

    def __init__(
        self, loader: MetadataLoader, max_depth: int, exclude: str = ""
    ) -> None:
        self.loader = loader
        self.max_depth = max_depth
        self.exclude = exclude.casefold()

    def build(self, root: str, version: str) -> DependencyGraph:
        """Fetch reachable dependencies while respecting depth and filter."""
        graph = DependencyGraph(root)
        if self.is_excluded(root):
            return graph
        queue: deque[tuple[str, str, int]] = deque([(root, version, 0)])
        visited: set[str] = set()
        self.visit_next(queue, visited, graph)
        return graph

    def visit_next(
        self,
        queue: deque[tuple[str, str, int]],
        visited: set[str],
        graph: DependencyGraph,
    ) -> None:
        """Process one BFS queue item and recurse to the next item."""
        if not queue:
            return
        package, version, depth = queue.popleft()
        if package in visited:
            self.visit_next(queue, visited, graph)
            return
        visited.add(package)
        metadata = self.loader(package, version)
        dependencies = self.filtered_dependencies(metadata.dependencies)
        dependency_names = [dep.name for dep in dependencies]
        graph.add_package(package, metadata.version, dependency_names)
        if depth < self.max_depth:
            for dependency in dependencies:
                if dependency.name not in visited:
                    queue.append((dependency.name, "latest", depth + 1))
        self.visit_next(queue, visited, graph)

    def filtered_dependencies(
        self, dependencies: tuple[Dependency, ...]
    ) -> list[Dependency]:
        """Keep each non-excluded dependency once in declaration order."""
        result: list[Dependency] = []
        seen: set[str] = set()
        for dependency in dependencies:
            if self.is_excluded(dependency.name) or dependency.name in seen:
                continue
            seen.add(dependency.name)
            result.append(dependency)
        return result

    def is_excluded(self, package: str) -> bool:
        """Return whether a package name contains the exclusion substring."""
        return bool(self.exclude and self.exclude in package.casefold())


def test_graph_loader(
    adjacency: dict[str, list[str]],
) -> MetadataLoader:
    """Create a metadata loader backed by a local JSON adjacency mapping."""
    normalized = {
        normalize_name(package): (package, dependencies)
        for package, dependencies in adjacency.items()
    }

    def load(package: str, version: str) -> PackageMetadata:
        """Return synthetic test metadata for one graph node."""
        entry = normalized.get(normalize_name(package), (package, []))
        display_name, names = entry
        dependencies = tuple(Dependency(name) for name in names)
        actual_version = "test" if version == "latest" else version
        return PackageMetadata(display_name, actual_version, dependencies)

    return load
