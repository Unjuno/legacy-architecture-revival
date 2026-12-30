"""Summarize paired repeated construction and radius-one recovery."""
from pathlib import Path
from statistics import median
import sys
import json
from r665 import save


def audit(root):
    runs = []
    for seed in range(67301,67306):
        rows = json.loads((root/f'{seed}.json').read_text())['rows']
        raw = json.loads(Path(f'results/r673/{seed}.json').read_text())['rows']
        assert len(rows)==252 and [r['mask'] for r in rows]==[r['mask'] for r in raw]
        times = {}
        for k in ['compiled','hand16','hand26','full']:
            vals = [r['ns'][k] for r in rows]
            assert all(len(v)==3 and min(v)>0 for v in vals)
            times[k] = median(map(median,vals))
        full = sum(r['arms']['full']['pick']==r['mask'] for r in raw)
        exact = sum(r['hand26']==r['mask'] for r in rows)
        runs.append(dict(seed=seed,ns=times,ratio=times['full']/times['compiled'],
                         full=full,exact=exact,fallback=sum(r['fallback'] for r in rows)))
    def status(v):
        return 'PASS' if all(v) else 'FAIL' if not any(v) else 'UNCERTAIN'
    return dict(runs=runs,speed=status([r['ratio']>=2 for r in runs]),
                quality=status([r['full']-r['exact']<=2.52 for r in runs]))


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    save(root/'report.json',report)
    print(report)
