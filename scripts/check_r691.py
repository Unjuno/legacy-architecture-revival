"""Reconcile all batch totals with the R595 archive."""
from collections import defaultdict
import json
from pathlib import Path
import sys
from r665 import save


def audit(root):
    data = json.loads((root/'run.json').read_text())
    totals = defaultdict(int)
    report = {}
    seen = set()
    for seed,j,kind,batch,counts in data['rows']:
        key = seed,j,kind
        assert (key,batch) not in seen
        seen.add((key,batch))
        totals[key] += sum(counts)
        stats = report.setdefault(kind,dict(batches=0,changed=[0]*5,missing=[0]*5))
        stats['batches'] += 1
        for i,v in enumerate(counts):
            stats['changed'][i] += int(v>0)
            stats['missing'][i] += v
    old = [json.loads(row) for row in Path('results/r595/runs.jsonl').read_text().splitlines()]
    assert dict(totals)=={(v['seed'],v['j'],v['kind']):v['count'] for v in old}
    assert len(data['tables'])==15
    assert all(t['correct']==(t['arm']=='diverse') for t in data['tables'])
    report['pairs'] = [t['pair'] for t in data['tables'][::3]]
    report['status'] = 'PASS'
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    save(root/'report.json',result)
    print(result)
