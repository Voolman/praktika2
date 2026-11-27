"""Compute a dependency-first loading order and report graph cycles."""

from __future__ import annotations

from dataclasses import dataclass

from graph import DependencyGraph


@dataclass(frozen=True)
class OrderResult:
    """Hold one deterministic install order and all detected cycles."""

    packages: tuple[str, ...]
    cycles: tuple[tuple[str, ...], ...]


def installation_order(graph: DependencyGraph) -> OrderResult:
    """Return dependencies before dependants, ignoring cycle back-edges."""
    permanent: set[str] = set()
    active: list[str] = []
    order: list[str] = []
    cycles: list[tuple[str, ...]] = []
    visit(graph.root, graph, permanent, active, order, cycles)
    return OrderResult(tuple(order), tuple(cycles))


def visit(
    package: str,
    graph: DependencyGraph,
    permanent: set[str],
    active: list[str],
    order: list[str],
    cycles: list[tuple[str, ...]],
) -> None:
    """Depth-first postorder one node, recording recursion-stack cycles."""
    if package in permanent:
        return
    if package in active:
        start = active.index(package)
        cycle = tuple(active[start:] + [package])
        if cycle not in cycles:
            cycles.append(cycle)
        return
    active.append(package)
    for dependency in sorted(graph.edges.get(package, [])):
        visit(dependency, graph, permanent, active, order, cycles)
    active.pop()
    permanent.add(package)
    order.append(package)
