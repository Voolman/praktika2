"""Retrieve PyPI JSON metadata without invoking a package manager."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

@dataclass(frozen=True)
class Dependency:
    """Represent one direct dependency and its declared version constraint."""
    name: str
    specifier: str = ""


@dataclass(frozen=True)
class PackageMetadata:
    """Represent the selected package release and parsed dependencies."""

    name: str
    version: str
    dependencies: tuple[Dependency, ...]


def parse_requirement(value: str) -> Dependency | None:
    """Extract package name and version constraint from a PEP 508 string."""
    requirement, marker = split_marker(value)
    if marker and "extra" in marker and "==" in marker:
        return None
    requirement = requirement.strip()
    pattern = pattern = (
    r"^([A-Za-z0-9][A-Za-z0-9._-]*)"
    r"(?:\[[^]]+\])?\s*(.*)$"
)
    match = re.match(pattern, requirement)
    if not match:
        return None
    name = normalize_name(match.group(1))
    specifier = match.group(2).strip()
    if specifier:
        if not re.match(r"^(?:===|==|~=|!=|<=|>=|<|>)", specifier):
            return None
    return Dependency(name=name, specifier=specifier)


def split_marker(value: str) -> tuple[str, str]:
    """Separate a requirement from its marker expression."""
    sections = value.split(";", 1)
    marker_section_count = 2
    marker = sections[1].strip() if len(sections) == marker_section_count else ""
    return sections[0], marker


def normalize_name(name: str) -> str:
    """Normalize a distribution name according to PyPI comparison rules."""
    return re.sub(r"[-_.]+", "-", name).lower()


class PyPIClient:
    """Fetch release metadata from a PyPI-compatible JSON endpoint."""

    def __init__(self, repository: str, timeout: float = 15.0) -> None:
        self.repository = repository.rstrip("/")
        self.timeout = timeout

    def get_release(self, name: str, version: str) -> PackageMetadata:
        """Request release JSON and return parsed Requires-Dist entries."""
        encoded_name = urllib.parse.quote(name, safe="")
        url = f"{self.repository}/{encoded_name}/{version}/json"
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/json",
                "User-Agent": "dependency-graph/1.0",
            },
        )
        try:
            with urllib.request.urlopen(
                request, timeout=self.timeout
            ) as response:
                payload = json.load(response)
        except urllib.error.HTTPError as error:
            message = f"Repository returned HTTP {error.code}"
            raise ValueError(f"{message} for {name}=={version}") from error
        except urllib.error.URLError as error:
            message = f"Cannot reach package repository: {error.reason}"
            raise ValueError(message) from error
        except json.JSONDecodeError as error:
            message = "Repository returned invalid JSON metadata"
            raise ValueError(message) from error
        info = payload.get("info", {})
        actual_version = info.get("version") or version
        raw_dependencies = info.get("requires_dist") or []
        dependencies = tuple(
            dependency
            for item in raw_dependencies
            if (dependency := parse_requirement(item)) is not None
        )
        return PackageMetadata(
            name=normalize_name(info.get("name") or name),
            version=actual_version,
            dependencies=dependencies,
        )

    def get_latest(self, name: str) -> PackageMetadata:
        """Request the latest release from the package endpoint."""
        return self.get_release(name, "")


def fetch_package(
    client: PyPIClient, name: str, version: str
) -> PackageMetadata:
    """Fetch the requested release, resolving the special latest version."""
    if version == "latest":
        encoded_name = urllib.parse.quote(name, safe="")
        url = f"{client.repository}/{encoded_name}/json"
        request = urllib.request.Request(
            url, headers={"Accept": "application/json"}
        )
        try:
            with urllib.request.urlopen(
                request, timeout=client.timeout
            ) as response:
                payload = json.load(response)
        except (urllib.error.URLError, urllib.error.HTTPError) as error:
            message = f"Cannot retrieve latest metadata for {name}: {error}"
            raise ValueError(message) from error
        except json.JSONDecodeError as error:
            message = "Repository returned invalid JSON metadata"
            raise ValueError(message) from error
        info = payload.get("info", {})
        actual_version = info.get("version")
        if not actual_version:
            raise ValueError(f"Repository did not provide a version for {name}")
        return client.get_release(name, actual_version)
    return client.get_release(name, version)
