"""Mode zero is scalar R519 and mode one uses SSSE3 for groups of 16+."""
from pathlib import Path
import sys
from r519 import run

run(Path(sys.argv[1]),sys.argv[2:4],52001)
