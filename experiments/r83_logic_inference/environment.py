"""Fail-closed runtime check for the frozen R83 CPU package lock."""

from __future__ import annotations

import importlib.metadata
import re
import sys
from pathlib import Path


_PIN = re.compile(r"^([A-Za-z0-9_.-]+)==([^\\\s]+)")


def validate_environment(lock_path: Path) -> int:
    """Require Python 3.12 and exact installed versions for every locked package."""
    if sys.version_info[:2] != (3, 12):
        raise RuntimeError(f"R83 lock targets Python 3.12, got {sys.version_info.major}.{sys.version_info.minor}")
    expected = {}
    for line in lock_path.read_text(encoding="utf-8").splitlines():
        match = _PIN.match(line.strip())
        if match:
            name = re.sub(r"[-_.]+", "-", match.group(1)).lower()
            expected[name] = match.group(2)
    if not expected:
        raise RuntimeError("R83 dependency lock contains no exact package pins")
    mismatches = []
    for name, version in expected.items():
        try:
            installed = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            installed = None
        if installed != version:
            mismatches.append((name, version, installed))
    if mismatches:
        sample = ", ".join(f"{name}: expected {expected}, found {actual}" for name, expected, actual in mismatches[:8])
        raise RuntimeError(f"installed environment differs from R83 lock ({len(mismatches)} packages): {sample}")
    return len(expected)
