"""Replay both graph sizes with a fixed-arm comparison denominator."""
from check_r809 import analyze,replay,np,sizes
from r811 import Path,sys,json,frozen,stream,execute,choose,arms,tasks,fixed


def check(root):
    records = replay(root,frozen,stream,execute,choose,arms)
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    schedules = {}
    for row in rows:
        key = tuple(row['key'][:-1])
        labels = [l for _,l in row['queries']]
        assert schedules.setdefault(key,labels)==labels
        assert len(set(map(tuple,row['queries'])))==24
    assert len(schedules)==256
    result = {}
    for v in (32,96):
        subset = [(key[:5]+key[6:],t,p) for key,t,p in records if key[5]==v]
        stats = analyze(subset,arms,tasks,811)
        stats.pop('status')
        stats.pop('ratio')
        stats.pop('ci')
        x = np.array([t for _,t,_ in subset])
        ix = np.random.default_rng(811).integers(16,size=(10000,16))
        means = x.reshape(16,64,-1).mean(1)[ix].mean(1)
        lo,hi = np.quantile(means[:,-1]/means[:,:3].min(1),[.025,.975])
        stats['ratio'] = x[:,-1].mean()/x[:,:3].mean(0).min()
        stats['ci'] = [lo,hi]
        stats['positive'] = np.mean([np.mean(row['expected'][:k]) for row in rows
                                     if row['key'][-1]==v for k in sizes])
        stats['loss_us'] = stats['projected_us']['linear']-stats['retrospective_us']
        result[v] = stats
    lo,hi = result[96]['ci']
    result['status'] = 'PASS' if hi<=.95 else 'FAIL' if lo>.95 else 'UNCERTAIN'
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = check(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
