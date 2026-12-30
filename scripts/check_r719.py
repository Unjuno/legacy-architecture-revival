"""Run the R717 independent replay with the extra agreement bins."""
from pathlib import Path
import sys
from check_r717 import check

if __name__ == '__main__':
    check(Path(sys.argv[1]), agreement=True)
