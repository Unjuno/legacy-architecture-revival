"""Matched three-round acquisition with and without a frozen neural predictor."""
from pathlib import Path
import sys
from r376 import main

if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2],sys.argv[3],377)
