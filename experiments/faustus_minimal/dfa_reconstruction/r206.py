"""Acquire eight-probe and three-probe potential outcomes."""
from pathlib import Path
import sys
from acquisition import acquire
from r205 import record

if __name__ == '__main__':
    acquire(Path(sys.argv[1]),sys.argv[2],20601,56,
            [i for i in range(189,206) if i!=199],record)
