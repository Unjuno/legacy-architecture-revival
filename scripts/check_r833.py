"""Replay child workload predictions and retain all skew levels per resampled seed."""
from r833 import Path,sys,json,fixture,arms,levels,checkpoints
from r829 import labels,acquire
from check_r820 import np,independent_collisions,independent_accepts


def verify(indexed):
    names = labels(acquire())
    assert len(names)==6 and 'Reference Resolution' in names
    for seed in range(83301,83317):
        for i in range(64):
            previous = None
            for level in levels:
                g,o,q = fixture(seed,i,names,level=level)
                hub, = (v for v,l in q if l=='Reference Resolution')
                if previous is not None:
                    prior,origins,questions = previous
                    assert origins==o and questions==q
                    assert all(a==b or (a[:2]==b[:2] and b[2]==hub)
                               for u in g for a,b in zip(prior[u],g[u],strict=True))
                previous = g,o,q
                hits = independent_collisions(independent_accepts(g,o))
                pairs = {(v,l) for v,_,_,l in hits}
                answers = [x in pairs for x in q]
                for m in arms:
                    assert indexed[seed,level,m]['answers'][i]==answers


def describe(x,ix):
    means = x[ix].mean(1)
    return dict(mean=dict(zip(arms,x.mean(0).tolist())),
                median=dict(zip(arms,np.median(x,axis=0).tolist())),
                ranges=dict(zip(arms,[[float(min(t)),float(max(t))] for t in x.T])),
                ratio=x[:,2].mean()/x[:,0].mean(),
                ci=np.quantile(means[:,2]/means[:,0],[.0125,.9875]).tolist())


def analyze(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    indexed = {(r['seed'],r['level'],r['arm']):r for r in rows}
    assert len(indexed)==len(rows)==144
    assert all(len(r['answers'])==64 for r in rows)
    verify(indexed)
    ix = np.random.default_rng(833).integers(16,size=(10000,16))
    report = {}
    for count in (0,*checkpoints):
        report[count] = {}
        for field in ('rss_kib','hwm_kib'):
            values = np.array([[[indexed[s,l,m]['samples'][str(count)][field]
                                 for m in arms] for l in levels] for s in range(83301,83317)])
            assert (values>0).all()
            report[count][field] = {level:describe(values[:,i],ix) for i,level in enumerate(levels)}
            report[count][field]['all'] = describe(values.mean(1),ix)
    intervals = [r['all']['ci'] for r in report[64].values()]
    report['status'] = ('PASS' if all(hi<=.9 for lo,hi in intervals) else
                        'FAIL' if any(lo>.9 for lo,hi in intervals) else 'UNCERTAIN')
    return report


if __name__=='__main__':
    root = Path(sys.argv[1])
    report = analyze(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(report,indent=2),file=f)
