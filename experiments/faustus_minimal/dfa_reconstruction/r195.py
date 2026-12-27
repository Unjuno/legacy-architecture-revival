"""Paired probe policies with identical initial evidence and flip streams."""
import sys
from pathlib import Path
from acquisition import acquire
from r190 import record

if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(exist_ok=True)
    arm = sys.argv[3]
    if arm not in ("uniform", "novelty"):
        raise SystemExit("choose uniform or novelty")
    acquire(root/arm, sys.argv[2], 19501, 56, list(range(189, 195)),
            record, novelty=arm == "novelty")
