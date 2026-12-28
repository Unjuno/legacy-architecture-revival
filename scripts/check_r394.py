"""Replay the archived scalar-verified bank and compare fixed-panel policies."""
import json
from pathlib import Path
import sys
from check_r391 import check

if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root,reuse=True,panel=True)
    with (root/'summary.json').open('x') as out:
        print(json.dumps(result,indent=2),file=out)
