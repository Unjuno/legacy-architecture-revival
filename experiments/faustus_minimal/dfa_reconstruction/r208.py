"""Run the identical tasks with and without a shortlist rebuild at 48."""
from pathlib import Path
import sys

from acquisition import acquire
from r190 import record
from r193 import refresh


def replace(lib, trace, extra, pool, cutoff, log):
    pool[:] = refresh(lib, trace, extra, pool, cutoff, log)


if __name__ == '__main__':
    root = Path(sys.argv[1])
    root.mkdir(exist_ok=True)
    name = sys.argv[3]
    hook = {'frozen': None, 'fresh': replace}[name]
    acquire(root/name, sys.argv[2], 20801, 56,
            [i for i in range(189,208) if i != 199], record, hook)
