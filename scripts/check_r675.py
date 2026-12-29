"""Check exact index semantics and recompute amortized build times."""
from pathlib import Path
from statistics import median
import json
import sys
from r675 import select, compile_index
from r665 import save


def audit(root):
    index = compile_index()
    try:
        select(index,[1,1],[0,1])
    except ValueError:
        pass
    else:
        raise AssertionError('contradiction accepted')
    result = []
    for seed in range(67301,67306):
        run = json.loads((root/f'{seed}.json').read_text())
        ref = json.loads(Path(f'results/r673/{seed}.json').read_text())
        assert len(run['rows'])==252
        for row in ref['rows']:
            assert select(index,row['ids'],row['labels'])==row['arms']['full']['pick']
        for k,v in run['med_ns'].items():
            assert all(len(r[k])==3 and min(r[k])>0 for r in run['rows'])
            assert v==median(median(r[k]) for r in run['rows'])
            for n,c in run['amortized_ns'].items():
                assert c[k]==v+run['offline_ns'][k]/int(n)
        ratio = {n:a['full']/a['index'] for n,a in run['amortized_ns'].items()}
        m = run['med_ns']
        delta = m['full']-m['index']
        result.append(dict(seed=seed,ratio=ratio,bytes=run['bytes'],med=m,
                           crossover=int(run['offline_ns']['index']//delta)+1 if delta>0 else None))
    passed = [r['ratio']['100']>=2 for r in result]
    return dict(runs=result,status='PASS' if all(passed) else 'FAIL' if not any(passed) else 'UNCERTAIN')


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = audit(root)
    save(root/'report.json',report)
    print(report)
