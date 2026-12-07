# R84 amendment 003: observed CPU Torch version

Registered 2026-12-07 before R84 data generation or model training. This amendment changes only the pinned CPU training-library version; the model, seeds, initialization, optimizer, schedule, features, decision gates, and inference runtime remain unchanged.

## Reason

The host has PyTorch `2.6.0+cpu`; local package caches and workspace searches found no PyTorch 2.10 distribution. The protocol's placeholder requirement for a compatible Torch 2.10 CPU build therefore cannot be met on the available authorized environment without adding an unverified dependency source. The installed package inventory is recorded in `experiments/r84_marker_reachability/pip-freeze.txt`, and the module entrypoint hash is in `installed_artifacts.json`.

## Amendment

- Use PyTorch `2.6.0+cpu` for offline training/export, with deterministic CPU algorithms enabled and one thread.
- The timed inference route remains NumPy float32; no PyTorch module is imported in the inference worker.
- Record exact Python, NumPy, Torch, NetworkX and threadpoolctl versions plus the installed inventory with each archive. Save exported weight hashes and verify NumPy score replay.
- Treat any library-specific training numerical behavior as a portability limitation. The comparison is within this registered host/backend; no cross-version equivalence claim is made.

No R84 data, training, model outputs, or timings existed when registered. No outcomes or thresholds are changed.
