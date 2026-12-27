"""Generate both potential outcomes. Allocation runs separately."""
import sys
from pathlib import Path
from acquisition import acquire
from r190 import record

if __name__ == "__main__":
    acquire(Path(sys.argv[1]), sys.argv[2], 19201, 56, [189, 190, 191], record)
