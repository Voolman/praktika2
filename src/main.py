"""CLI entry point for the Python dependency graph visualizer."""

from __future__ import annotations

import sys

from config import parse_settings, print_settings
from metadata import PyPIClient, fetch_package


def main() -> int:
    """Parse settings, report configuration, and run available project stages."""
    try:
        settings = parse_settings()
        print_settings(settings)
        if settings.test_repo:
            print("test repository graph loading is added in stage 3")
            return 0
        client = PyPIClient(settings.repository)
        package = fetch_package(client, settings.package, settings.version)
        print(f"direct_dependencies={len(package.dependencies)}")
        for dependency in package.dependencies:
            print(f"{dependency.name}{dependency.specifier}")
        return 0
    except (ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
