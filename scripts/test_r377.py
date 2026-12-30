from pathlib import Path
import sys
from test_r376 import audit

if __name__=='__main__':
    audit(Path(sys.argv[1]),sys.argv[2],377)
