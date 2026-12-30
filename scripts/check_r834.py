"""Independent replay and paired difference in whole-process memory ratios."""
from r834 import Path,sys,json,mixed,conditions,checkpoints
from check_r833 import labels,acquire,np,independent_accepts,independent_collisions


def analyze(root):
    seeds = range(83401,83417)
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    indexed = {(row['seed'],row['arm'],row['retain']):row for row in rows}
    assert len(indexed)==len(rows)==64
    names = labels(acquire())
    for seed in seeds:
        expected = []
        for i in range(64):
            g,o,q = mixed(seed,i,names)
            hits = independent_collisions(independent_accepts(g,o))
            pairs = {(v,l) for v,_,_,l in hits}
            expected.append([p in pairs for p in q])
        for m,keep in conditions:
            assert indexed[seed,m,keep]['answers']==expected
    ix = np.random.default_rng(834).integers(16,size=(10000,16))
    result = {}
    for n in (0,*checkpoints):
        result[n] = {}
        for field in ('rss_kib','hwm_kib'):
            x = np.array([[indexed[s,m,k]['samples'][str(n)][field]
                           for m,k in conditions] for s in seeds])
            assert (x>0).all()
            draws = x[ix].mean(1)
            delta = draws[:,3]/draws[:,2]-draws[:,1]/draws[:,0]
            a,b,c,d = x.mean(0)
            result[n][field] = dict(mean=[a,b,c,d],median=np.median(x,0).tolist(),
                ranges=[[int(min(t)),int(max(t))] for t in x.T],
                savings_kib=[a-b,c-d],ratios=[b/a,d/c],difference=d/c-b/a,
                ci=np.quantile(delta,[.025,.975]).tolist())
    lo,hi = result[64]['rss_kib']['ci']
    result['status'] = 'PASS' if lo>=.05 else 'FAIL' if hi<.05 else 'UNCERTAIN'
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = analyze(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
