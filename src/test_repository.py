"""Load and validate a local graph fixture for test-repository mode."""

from __future__ import annotations

import json
from pathlib import Path


def load_adjacency(path: Path) -> dict[str, list[str]]:
    """Read a JSON package-to-dependencies mapping from disk."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        message = f"Invalid graph JSON at line {error.lineno}"
        raise ValueError(message) from error
    if not isinstance(data, dict):
        raise ValueError("Test repository must be a JSON object")
    adjacency: dict[str, list[str]] = {}
    for package, dependencies in data.items():
        if not isinstance(package, str) or not isinstance(dependencies, list):
            message = "Each entry must map a package name to a list"
            raise ValueError(message)
        if not all(isinstance(item, str) for item in dependencies):
            raise ValueError(f"Dependencies of {package} must all be strings")
        adjacency[package] = dependencies
    return adjacency
