"""Exhaustive fresh-panel verification and registered speed and peak checks."""
import gzip
import json
from pathlib import Path
import sys
from check_r390 import verify,report

if __name__=='__main__':
    root = Path(sys.argv[1])
    stats = verify(root,sys.argv[2],compact=True,integrated=True)
    with (root/'audit.json').open('x') as out:
        print(json.dumps(stats,indent=2),file=out)
    summary = report(root,seed=395,saving=.50,time_only=True)
    # Descriptive only. Keep IPC and calibration distinct from registered native time.
    runs = json.loads((root/'meta.json').read_text())['runs']
    assert all(w['catalogue_bytes']==13505068 and w['graphs']==160675 for w in runs)
    with gzip.open(root/'tasks.jsonl.gz') as src:
        rows = list(map(json.loads,src))
    summary['calibration_ns'] = sum(t['cal_ns'] for t in rows)
    for a,arm in summary['arms'].items():
        arm['process_with_io_ns'] = [
            sum(w['input_ns']+w['wall_ns'] for w in runs if w['arm']==a and w['rep']==rep)
            for rep in range(3)]
        arm['seed_native_ns'] = {}
        for seed in range(39501,39504):
            setup = sorted(w['setup_ns'] for w in runs if w['seed']==seed and w['arm']==a)[1]
            elapsed = sum(sorted(z['total'] for z in row['runs'] if z['arm']==a)[1]
                          for row in rows if row['key']//10000==seed)
            arm['seed_native_ns'][seed] = elapsed+setup
        assert sum(arm['seed_native_ns'].values())==arm['native_ns']
    summary['equivalence'] = 'PASS'
    peaks = {a:max(s['peak_kib']) for a,s in summary['arms'].items()}
    summary['peak'] = dict(max_kib=peaks,status='PASS' if peaks['H']<=peaks['B'] else 'FAIL')
    with (root/'summary.json').open('x') as out:
        print(json.dumps(summary,indent=2),file=out)
