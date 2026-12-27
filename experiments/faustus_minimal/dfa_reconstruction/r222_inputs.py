"""Reproduce mode 2 on fresh tasks and retain the native shortlist digest."""
from pathlib import Path
import sys
from acquisition import acquire

if __name__=='__main__':
    acquire(Path(sys.argv[1]),sys.argv[2],22201,40,
            [i for i in range(189,222) if i not in (199,220)],None)
