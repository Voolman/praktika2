"""Tests for breadth-first dependency graph construction."""

import tempfile
import unittest
from pathlib import Path

from graph import GraphBuilder, test_graph_loader
from test_repository import load_adjacency


class GraphTests(unittest.TestCase):
    """Verify breadth-first traversal on cyclic and filtered graphs."""

    def setUp(self) -> None:
        self.folder = tempfile.TemporaryDirectory()
        self.fixture = Path(self.folder.name) / "graph.json"
        self.fixture.write_text(
            '{"A":["B","C"],"B":["D"],"C":["D","skip-me"],'
            '"D":["A"],"skip-me":[]}',
            encoding="utf-8",
        )
        self.loader = test_graph_loader(load_adjacency(self.fixture))

    def tearDown(self) -> None:
        self.folder.cleanup()

    def test_bfs_expands_reachable_nodes_once(self) -> None:
        graph = GraphBuilder(self.loader, 5).build("A", "1")
        self.assertEqual(set(graph.edges), {"a", "b", "c", "d", "skip-me"})
        self.assertEqual(graph.edges["d"], ["a"])

    def test_max_depth_limits_expansion(self) -> None:
        graph = GraphBuilder(self.loader, 1).build("A", "1")
        self.assertEqual(set(graph.edges), {"a", "b", "c"})
        self.assertIn("d", graph.nodes())
        self.assertEqual(graph.edges["b"], ["d"])

    def test_exclusion_substring_filters_nodes_and_edges(self) -> None:
        graph = GraphBuilder(self.loader, 5, "skip").build("A", "1")
        self.assertNotIn("skip-me", graph.nodes())
        self.assertNotIn("skip-me", graph.edges["c"])

    def test_root_filter_returns_empty_graph(self) -> None:
        graph = GraphBuilder(self.loader, 5, "a").build("A", "1")
        self.assertEqual(graph.nodes(), set())

    def test_invalid_fixture_shape_is_rejected(self) -> None:
        self.fixture.write_text("[]", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "JSON object"):
            load_adjacency(self.fixture)


if __name__ == "__main__":
    unittest.main()
