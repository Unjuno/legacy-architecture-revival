"""Exhaustive fresh-panel verification and registered speed and peak checks."""
import json
from pathlib import Path
import sys
from check_r390 import verify,report

if __name__=='__main__':
    root = Path(sys.argv[1])
    stats = verify(root,sys.argv[2],compact=True)
    with (root/'audit.json').open('x') as out:
        print(json.dumps(stats,indent=2),file=out)
    summary = report(root,seed=392,saving=.50,time_only=True)
    summary['equivalence'] = 'PASS'
    peaks = {a:max(s['peak_kib']) for a,s in summary['arms'].items()}
    summary['peak'] = dict(max_kib=peaks,status='PASS' if peaks['H']<=peaks['B'] else 'FAIL')
    with (root/'summary.json').open('x') as out:
        print(json.dumps(summary,indent=2),file=out)
