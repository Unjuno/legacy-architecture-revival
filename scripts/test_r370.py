from pathlib import Path
import sys
from test_r368 import check

if __name__=='__main__':
    check(Path(sys.argv[1]),sys.argv[2],369,matched=True)
