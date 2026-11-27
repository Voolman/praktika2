"""Command-line settings and validation for the dependency visualizer."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    """Store validated user-provided application settings."""

    package: str
    repository: str
    test_repo: Path | None
    version: str
    ascii_tree: bool
    install_order: bool
    max_depth: int
    exclude: str
    output_format: str


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser for all supported settings."""
    parser = argparse.ArgumentParser(
        description="Python dependency graph visualizer"
    )
    parser.add_argument(
        "--package", required=True, help="Package name to analyze"
    )
    parser.add_argument(
        "--repository", default="https://pypi.org/pypi",
        help="Base URL of a PyPI-compatible JSON API",
    )
    parser.add_argument("--test-repo", type=Path, help="JSON test graph path")
    parser.add_argument(
        "--version", default="latest", help="Requested package version"
    )
    parser.add_argument(
        "--ascii", action="store_true", help="Print ASCII dependency tree"
    )
    parser.add_argument(
        "--install-order", action="store_true",
        help="Print dependencies first in installation order",
    )
    parser.add_argument(
        "--max-depth", type=int, default=3, help="Maximum graph depth"
    )
    parser.add_argument(
        "--exclude", default="", help="Exclude names containing text"
    )
    parser.add_argument(
        "--format", choices=("summary", "plantuml", "all"), default="summary",
        dest="output_format", help="Output representation",
    )
    return parser


def parse_settings(arguments: list[str] | None = None) -> Settings:
    """Parse options and reject invalid values with argparse diagnostics."""
    namespace = build_parser().parse_args(arguments)
    if namespace.max_depth < 0:
        raise ValueError("--max-depth must be zero or greater")
    if not namespace.package.strip():
        raise ValueError("--package must not be empty")
    if namespace.test_repo and not namespace.test_repo.is_file():
        message = f"Test repository does not exist: {namespace.test_repo}"
        raise ValueError(message)
    return Settings(
        package=namespace.package.strip(),
        repository=namespace.repository.rstrip("/"),
        test_repo=namespace.test_repo,
        version=namespace.version.strip(),
        ascii_tree=namespace.ascii,
        install_order=namespace.install_order,
        max_depth=namespace.max_depth,
        exclude=namespace.exclude,
        output_format=namespace.output_format,
    )


def print_settings(settings: Settings) -> None:
    """Print user-configurable values in key-value form."""
    for key, value in vars(settings).items():
        print(f"{key}={value if value is not None else ''}")
