from pathlib import Path
import sys
import json
from r371_redundancy import report

if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1]),372),indent=2))
