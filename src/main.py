"""CLI entry point for the Python dependency graph visualizer."""

from __future__ import annotations

import sys

from config import parse_settings, print_settings


def main() -> int:
    """Parse settings, report configuration, and run available project stages."""
    try:
        settings = parse_settings()
        print_settings(settings)
        return 0
    except (ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
