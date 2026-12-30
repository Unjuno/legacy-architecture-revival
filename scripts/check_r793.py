"""Paired full acquisition timing and separately traced allocation summaries."""
from check_r792 import Path,sys,json,np,analyze

arms = ('dictionaries','direct','full')


def check(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    result = analyze(rows,79301,arms,793,1,.05)
    lo,hi = result['total']['direct']['ci']
    result['decision'] = 'PASS' if hi<=.8 else 'FAIL' if lo>.8 else 'UNCERTAIN'
    result['memory'] = {}
    for arm in arms:
        mem = np.array([r['memory'][arm] for r in rows])
        result['memory'][arm] = dict(mean=mem.mean(0).tolist(),median=np.median(mem,axis=0).tolist(),
                                     span=[mem.min(0).tolist(),mem.max(0).tolist()])
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = check(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
    print(report['decision'],report['events'])
    for arm in arms:
        print(arm,report['total'][arm],report['memory'][arm]['mean'])
