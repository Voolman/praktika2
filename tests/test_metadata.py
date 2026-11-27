"""Tests for metadata retrieval and dependency parsing."""

import io
import json
import unittest
from unittest.mock import patch

from metadata import (
    PyPIClient,
    fetch_package,
    normalize_name,
    parse_requirement,
)


class MetadataTests(unittest.TestCase):
    """Test package-name normalization and PyPI response handling."""

    def test_normalize_name(self) -> None:
        self.assertEqual(normalize_name("My_Package.Name"), "my-package-name")

    def test_parse_requirement_with_extras_and_marker(self) -> None:
        requirement = "Foo_Bar[baz]>=1.2; python_version < '4'"
        dependency = parse_requirement(requirement)
        self.assertEqual(dependency.name, "foo-bar")
        self.assertEqual(dependency.specifier, ">=1.2")

    def test_parse_invalid_requirement(self) -> None:
        self.assertIsNone(parse_requirement("not a valid requirement !"))

    def test_optional_extra_is_not_enabled_by_default(self) -> None:
        self.assertIsNone(parse_requirement("proxy; extra == 'socks'"))

    def test_fetch_exact_release(self) -> None:
        body = {
            "info": {
                "name": "Demo_Package", "version": "1.2.0",
                "requires_dist": ["alpha>=2", "beta; extra == 'test'"],
            }
        }
        response = io.BytesIO(json.dumps(body).encode())
        with patch("urllib.request.urlopen", return_value=response):
            result = PyPIClient("https://example.test/pypi").get_release(
                "demo-package", "1.2.0"
            )
        self.assertEqual(result.name, "demo-package")
        self.assertEqual(result.version, "1.2.0")
        self.assertEqual([dep.name for dep in result.dependencies], ["alpha"])

    def test_fetch_latest_uses_returned_version(self) -> None:
        latest = {"info": {"name": "demo", "version": "3.0"}}
        exact = {
            "info": {"name": "demo", "version": "3.0", "requires_dist": []}
        }
        with patch(
            "urllib.request.urlopen",
            side_effect=[io.BytesIO(json.dumps(latest).encode()),
                         io.BytesIO(json.dumps(exact).encode())],
        ):
            client = PyPIClient("https://example.test/pypi")
            result = fetch_package(client, "demo", "latest")
        self.assertEqual(result.version, "3.0")


if __name__ == "__main__":
    unittest.main()
