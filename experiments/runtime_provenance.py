"""Read installed distribution identity without importing its runtime package."""
from __future__ import annotations

import hashlib
from importlib import metadata
from pathlib import Path


def distribution_tree_hash(distribution_name: str, package_directory: str) -> str:
    """Hash one installed package directory using distribution metadata only.

    The function intentionally never imports the target package. This lets a
    benchmark coordinator validate installed assets before launching clean
    method workers without contaminating their module state or RSS.
    """
    dist = metadata.distribution(distribution_name)
    relative_init = Path(package_directory) / "__init__.py"
    files = dist.files or ()
    init_entry = next((item for item in files if Path(str(item)) == relative_init), None)
    if init_entry is None:
        raise FileNotFoundError(
            f"distribution {distribution_name!r} has no {relative_init} entry"
        )
    init_path = Path(dist.locate_file(init_entry)).resolve()
    root = init_path.parent
    if not init_path.is_file():
        raise FileNotFoundError(init_path)
    digest = hashlib.sha256()
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
    return digest.hexdigest()
