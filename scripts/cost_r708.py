"""Descriptive reconstruction from paired repeated measurements, in ns."""
import json
from pathlib import Path
from statistics import median
import sys

for seed in range(70701, 70706):
    episodes = json.loads((Path(sys.argv[1]) / f"{seed}.json").read_text())
    assert len(episodes) == 150
    for arm in ("original", "float", "byte"):
        costs = [sum(median(row[arm]) for row in rows)
                 + (ns if arm == "byte" else 0) for _, ns, rows in episodes]
        print(seed, arm, median(costs))
