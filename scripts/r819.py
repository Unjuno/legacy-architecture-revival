"""Replicate the lazy branch swap at the R814 intermediate sizes."""
from r818 import Path,sys,json,np,execute,choose,allocation,measure,frozen
from r814 import paired,vertices
from check_r817 import analyze
from statistics import median

arms = ('filtered','lazy','pool_filtered','pool_lazy')


def stream():
    return paired(first=81901,vertices=vertices)


def check(root):
    report = analyze(root,stream,frozen,execute,choose,arms,819,['pool_filtered'],.95,
                     memory=True,size_count=2)
    data = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    peaks = list(map(json.loads,(root/'allocation.jsonl').read_text().splitlines()))
    schedules = {}
    for r in data:
        labels = [label for _,label in r['queries']]
        assert schedules.setdefault(tuple(r['key'][:-1]),labels)==labels
    assert len(schedules)==256
    for v in vertices:
        report[v] = {m:dict(
            mean_us=np.mean([median(r[k][m]) for r in data if r['key'][-1]==v
                             for k in ('1','3','6','24')])/1000,
            mean_peak_bytes=np.mean([r[m] for r in peaks if r['key'][-1]==v]))
            for m in arms}
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    if '--check' in sys.argv:
        result = check(root)
        with (root/'summary.json').open('x') as f:
            print(json.dumps(result,indent=2),file=f)
    else:
        measure(root,frozen,stream,execute,arms,819)
        allocation(root,stream,arms,frozen(),execute)
