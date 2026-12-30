"""Replay exact source masks and count cache hits outside timed calls."""
from check_r820 import verify,analyze,np
from r821 import Path,sys,json,cases,builder,arms


def trace(g,jobs,expected):
    run = builder(g,'cached')
    seen = set()
    calls = 0
    within = 0
    across = 0
    batch = set()
    def record(frame,event,arg):
        nonlocal calls,within,across
        if event=='call' and frame.f_code.co_name=='sources':
            key = frame.f_locals['node'],frame.f_locals['state']
            calls += 1
            if key in batch:
                within += 1
            elif key in seen:
                across += 1
            batch.add(key)
    prior = sys.getprofile()
    try:
        sys.setprofile(record)
        for (o,q),answers in zip(jobs,expected,strict=True):
            batch.clear()
            assert run(o,q)==answers
            seen.update(batch)
    finally:
        sys.setprofile(prior)
    assert calls==len(seen)+within+across and calls>=96
    return [calls,len(seen),within,across]


def check(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    peaks = list(map(json.loads,(root/'peaks.jsonl').read_text().splitlines()))
    result = analyze(rows,verify(rows,cases,arms,builder),arms,821,.90,controls=2)
    traces = []
    for p,r,(key,g,jobs) in zip(peaks,rows,cases(),strict=True):
        assert p['key']==list(key) and all(p[m]>0 for m in arms)
        traces.append(trace(g,jobs,r['expected']))
    result['source_counts'] = np.sum(traces,axis=0).tolist()
    result['mean_peak_bytes'] = {m:np.mean([p[m] for p in peaks]) for m in arms}
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
