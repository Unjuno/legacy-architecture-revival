"""Shared input schema helpers for the preregistered R101 pilot."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

PROGRAM_SEEDS = (101, 202, 303)
DATA_SEEDS = {
    101: {"fit": 10101, "development": 10102},
    202: {"fit": 20201, "development": 20202},
    303: {"fit": 30301, "development": 30302},
}
MODEL_SEEDS = (41001, 41003, 41007)
BASE_RELATIONS = (0, 1, 2, 3)
DERIVED_RELATIONS = (4, 5, 6, 7)
RELATIONS = tuple(range(8))
NODE_COUNT = 32
CLUSTERS_PER_SPLIT = 1200
QUERIES_PER_CLUSTER = 8
# Full finite ordered-pair domain ensures every attainable depth stratum can be
# selected without silently dropping graph clusters due to candidate sampling.
CANDIDATE_PAIRS_PER_HEAD = NODE_COUNT * (NODE_COUNT - 1)
DEPTHS = (1, 2, 3, 4)


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: str | Path):
    with Path(path).open() as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def write_jsonl(path: str | Path, rows):
    with Path(path).open("x") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def make_program(seed: int) -> dict:
    """Create the frozen four-rule linear program from its registered PCG64 seed."""
    import numpy as np

    rng = np.random.Generator(np.random.PCG64(seed))
    base_order = [int(x) for x in rng.permutation(np.asarray(BASE_RELATIONS))]
    ordered_distinct = [(a, b) for a in base_order for b in base_order if a != b]
    first = ordered_distinct[int(rng.integers(0, len(ordered_distinct)))]
    rules = [{"body": [int(first[0]), int(first[1])], "head": 4}]
    for head, prior in ((5, 4), (6, 5), (7, 6)):
        base = int(rng.choice(np.asarray(BASE_RELATIONS)))
        if int(rng.integers(0, 2)) == 0:
            body = [prior, base]
        else:
            body = [base, prior]
        rules.append({"body": body, "head": head})
    return {
        "program_seed": int(seed),
        "relation_vocabulary": {"base": list(BASE_RELATIONS), "derived": list(DERIVED_RELATIONS)},
        "rules": rules,
    }


def canonical_rules(program: dict) -> dict[tuple[int, int], int]:
    return {(int(row["body"][0]), int(row["body"][1])): int(row["head"])
            for row in program["rules"]}


def verify_freeze(path: str | Path, require_clean: bool = False) -> dict:
    manifest = json.loads(Path(path).read_text())
    current = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if manifest.get("git_commit") != current:
        raise RuntimeError("source commit differs from frozen pilot")
    if require_clean:
        status = subprocess.check_output(["git", "status", "--porcelain"], text=True)
        if status.strip():
            raise RuntimeError("working tree must be clean before data generation")
    for row in manifest.get("files", []):
        file_path = Path(row["path"])
        if not file_path.is_file() or sha256_file(file_path) != row["sha256"]:
            raise RuntimeError(f"frozen source hash mismatch: {file_path}")
    return manifest
