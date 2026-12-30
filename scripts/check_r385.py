"""Run shared scalar audit and paired analysis on fresh tasks."""
import json
from pathlib import Path
import sys
from test_r384 import audit
from r384_analysis import report

root = Path(sys.argv[1])
workers = json.loads((root/'meta.json').read_text())['runs']
assert len(workers)==27 and {(w['seed'],w['arm'],w['rep']) for w in workers}=={
    (s,a,i) for s in range(38501,38504) for a in 'BHS' for i in range(3)}
stats = audit(root,fresh=True)
with (root/'audit.json').open('x') as out:
    print(json.dumps(stats,indent=2),file=out)
with (root/'summary.json').open('x') as out:
    print(json.dumps(report(root,seed=385),indent=2),file=out)
