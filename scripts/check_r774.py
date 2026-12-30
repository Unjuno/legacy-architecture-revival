"""Validate every completion set with independent position-triple membership."""
from statistics import median
from check_r755 import keys, hits
from r774 import np, json, Path, sys, prior, signature, methods


def verify(ids,prefix):
    codes = [tuple(keys[i] in hits[p] for p in prefix) for i in ids]
    return [p for p,h in enumerate(hits) if p not in prefix and
            len({(code,keys[i] in h) for i,code in zip(ids,codes)})==len(ids)]


def audit(root):
    seen = prior()
    report = {}
    diffs = []
    for size in (8,10):
        test = []
        for seed in range(7741,7744):
            block = json.loads((root/f'{size}_{seed}.json').read_text())
            assert len(block['tasks'])==356
            for ids in block['rejected']+[t['ids'] for t in block['tasks']]:
                sig = signature(ids)
                assert sig not in seen and len(set(ids))==size
                seen.add(sig)
            for j,t in enumerate(block['tasks']):
                assert t['valid']==verify(t['ids'],t['teacher'][:3])
                assert t['teacher'][3] in t['valid']
                if j>=256:
                    assert set(t['rows'])==set(methods)
                    for m,r in t['rows'].items():
                        assert r['final'] in t['valid'] and len(r['ns'])==3
                        if m in ('scan','intersection'):
                            assert r['choice']==t['valid'][0]
                    test.append(t)
        stats = dict(singleton=sum(len(t['valid'])==1 for t in test),
                     mean_valid=np.mean([len(t['valid']) for t in test]))
        correct = {}
        for m in methods:
            correct[m] = np.array([int(t['rows'][m]['choice'] in t['valid']) for t in test])
            times = np.array([[median(sum(v[:n]) for v in t['rows'][m]['ns'])/1000
                               for n in (1,3)] for t in test])
            stats[m] = dict(first=int(correct[m].sum()),mean_us=times.mean(0).tolist(),
                            median_us=np.median(times,axis=0).tolist(),
                            range_us=[times.min(0).tolist(),times.max(0).tolist()])
            print(size,m,stats[m]['first'],np.round(times.mean(0),2))
        diff = correct['uniform']-correct['single']
        stats['changes'] = [int((diff==v).sum()) for v in (-1,0,1)]
        print(stats['singleton'],stats['mean_valid'],stats['changes'])
        diffs.extend(diff)
        report[size] = stats
    rng = np.random.default_rng(774)
    ix = rng.integers(100,size=(10000,6,100))+np.arange(6)[None,:,None]*100
    lo,hi = np.quantile(np.array(diffs)[ix].mean((1,2)),[.025,.975])
    report['delta'] = [np.mean(diffs),lo,hi,'PASS' if lo>=.05 else 'FAIL' if hi<.05 else 'UNCERTAIN']
    print(report['delta'])
    return report


if __name__=='__main__':
    report = audit(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x') as f:
        print(json.dumps(report,indent=2),file=f)
