"""Repeated target, different origin set on every occurrence."""
from collections import Counter
from r822 import Path,sys,random,stream,measure,profile,builder,arms
from check_r820 import verify,analyze,json,np


def cases():
    for key,g,jobs in stream(82301):
        nodes = random.Random(key[0]).sample(range(96),24)
        labels = sorted(l for _,l in jobs[0][1])
        seen = Counter()
        requests = []
        for o,q in jobs:
            origins = tuple(sorted(o.values()))
            offset = 6*seen[origins]
            seen[origins] += 1
            targets = dict(zip(labels,nodes[offset:offset+6],strict=True))
            requests.append((o,[(targets[l],l) for _,l in q]))
        assert len(seen)==4 and set(seen.values())=={4}
        yield key,g,requests


def check(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    peaks = list(map(json.loads,(root/'peaks.jsonl').read_text().splitlines()))
    for r,p in zip(rows,peaks,strict=True):
        assert r['key']==p['key']
        keys = [(tuple(sorted(o.values())),t,l) for o,q in r['jobs'] for t,l in q]
        assert len(set(keys))==len(keys)==96
        assert set(Counter(t for _,t,_ in keys).values())=={4}
    result = analyze(rows,verify(rows,cases,arms,builder),arms,823,.75,(16,),2)
    result['mean_peak_bytes'] = {m:np.mean([p[m] for p in peaks]) for m in arms}
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    if '--check' in sys.argv:
        result = check(root)
        with (root/'summary.json').open('x') as f:
            print(json.dumps(result,indent=2),file=f)
    else:
        measure(root,cases,arms,builder,823,(16,))
        profile(root,cases,arms,builder)
