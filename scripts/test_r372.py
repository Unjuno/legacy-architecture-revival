from pathlib import Path
import sys
from test_r371 import verify, check

if __name__=='__main__':
    root = Path(sys.argv[1])
    verify(root,372)
    check(root,sys.argv[2],372)
