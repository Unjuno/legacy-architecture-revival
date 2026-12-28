"""Exhaustive R177 check of fresh observations and native solvers."""
from pathlib import Path
import json
import sys
from check_r390 import verify

root = Path(sys.argv[1])
stats = verify(root,sys.argv[2],compact=True,integrated=True,panel400=True)
with (root/'panel_audit.json').open('x') as out:
    print(json.dumps(stats,indent=2),file=out)
