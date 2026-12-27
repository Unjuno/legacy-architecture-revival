"""Compare a third reply with an unused split after the first conflict."""
from pathlib import Path
import sys
from r337 import main

if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2],conflict=True)
