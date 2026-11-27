"""Tests for PlantUML and ASCII graph renderers."""

import unittest

from graph import DependencyGraph
from visualization import render_ascii, render_plantuml


class VisualizationTests(unittest.TestCase):
    """Verify readable graph output and safe cycle rendering."""

    def setUp(self) -> None:
        self.graph = DependencyGraph("a")
        self.graph.add_package("a", "1.0", ["b", "c"])
        self.graph.add_package("b", "2.0", ["c"])
        self.graph.add_package("c", "3.0", ["a"])

    def test_plantuml_contains_nodes_edges_and_closing_marker(self) -> None:
        output = render_plantuml(self.graph)
        self.assertTrue(output.startswith("@startuml"))
        self.assertIn("@enduml", output)
        self.assertIn(" --> ", output)
        self.assertIn("a\\n1.0", output)

    def test_ascii_tree_marks_shared_nodes_and_cycles(self) -> None:
        output = render_ascii(self.graph)
        self.assertTrue(output.startswith("a\n"))
        self.assertIn("(already shown)", output)
        self.assertLess(len(output.splitlines()), 10)

    def test_filtered_root_is_explained(self) -> None:
        graph = DependencyGraph("filtered")
        self.assertEqual(render_ascii(graph), "(root filtered out)")


if __name__ == "__main__":
    unittest.main()
