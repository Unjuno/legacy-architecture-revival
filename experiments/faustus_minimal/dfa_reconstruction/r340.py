"""Commit diverse groups before observing replies."""
from pathlib import Path
import sys
from r339 import main

if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2],batch=True)
