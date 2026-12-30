"""Fixed-width candidate source comparison."""
from pathlib import Path
import sys
from r376 import main

if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2],sys.argv[3],379)
