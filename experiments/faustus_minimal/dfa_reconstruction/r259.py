"""Reuse R258 pairing and checks with explicit AVX2."""
from pathlib import Path
import sys
from r258 import main

if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2],"early259")
