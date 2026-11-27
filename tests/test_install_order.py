"""Tests for dependency-first order and cycle reporting."""

import unittest

from graph import DependencyGraph
from install_order import installation_order


class InstallOrderTests(unittest.TestCase):
    """Check order constraints and deterministic cycle handling."""

    def test_dependencies_precede_their_dependants(self) -> None:
        graph = DependencyGraph("app")
        graph.add_package("app", "1", ["left", "right"])
        graph.add_package("left", "1", ["base"])
        graph.add_package("right", "1", ["base"])
        graph.add_package("base", "1", [])
        result = installation_order(graph)
        positions = {name: index for index, name in enumerate(result.packages)}
        self.assertLess(positions["base"], positions["left"])
        self.assertLess(positions["base"], positions["right"])
        self.assertLess(positions["left"], positions["app"])
        self.assertEqual(result.cycles, ())

    def test_cycle_is_reported_without_infinite_recursion(self) -> None:
        graph = DependencyGraph("a")
        graph.add_package("a", "1", ["b"])
        graph.add_package("b", "1", ["c"])
        graph.add_package("c", "1", ["a"])
        result = installation_order(graph)
        self.assertEqual(result.packages, ("c", "b", "a"))
        self.assertEqual(result.cycles, (("a", "b", "c", "a"),))

    def test_disconnected_nodes_are_not_in_install_order(self) -> None:
        graph = DependencyGraph("root")
        graph.add_package("root", "1", [])
        graph.add_package("unused", "1", [])
        self.assertEqual(installation_order(graph).packages, ("root",))


if __name__ == "__main__":
    unittest.main()
