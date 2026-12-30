"""Keep input geometry, seeds and activation fixed. Increase the iteration budget."""
from pathlib import Path
import sys
from r654 import run

if __name__=='__main__':
    run(*map(Path,sys.argv[1:]),limit=750)
