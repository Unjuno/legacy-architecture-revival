"""Recreate every resident graph independently of the measured children."""
from r829 import Path,sys,json,fixture,labels,acquire,arms
from check_r820 import np,independent_collisions,independent_accepts


def analyze(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    indexed = {(r['seed'],r['arm']):r for r in rows}
    assert len(indexed)==len(rows)==48
    names = labels(acquire())
    seeds = range(82901,82917)
    for seed in seeds:
        answers = []
        for i in range(256):
            g,o,q = fixture(seed,i,names)
            hits = independent_collisions(independent_accepts(g,o))
            pairs = {(v,l) for v,_,_,l in hits}
            answers.append([x in pairs for x in q])
        for m in arms:
            assert answers==indexed[seed,m]['answers']
    ix = np.random.default_rng(829).integers(16,size=(10000,16))
    report = {}
    for n in ('0','1','64','256'):
        report[n] = {}
        for field in ('rss_kib','hwm_kib'):
            x = np.array([[indexed[s,m]['samples'][n][field] for m in arms] for s in seeds])
            assert (x>0).all()
            a = x[ix].mean(1)
            report[n][field] = dict(mean=dict(zip(arms,x.mean(0))),
                median=dict(zip(arms,np.median(x,0))),
                ranges=dict(zip(arms,[[int(min(t)),int(max(t))] for t in x.T])),
                ratio=x[:,2].mean()/x[:,0].mean(),
                ci=np.quantile(a[:,2]/a[:,0],[.025,.975]).tolist())
    lo,hi = report['256']['rss_kib']['ci']
    report['status'] = 'PASS' if hi<=.9 else 'FAIL' if lo>.9 else 'UNCERTAIN'
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = analyze(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
