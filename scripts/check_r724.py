"""Report ratios and numeric payload separately."""
from r724 import np, json, Path, sys, save, verify

if __name__=='__main__':
    verify()
    root = Path(sys.argv[1])
    rows = []
    for seed in range(72301,72306):
        raw = json.loads((root/f'{seed}.json').read_text())
        assert raw['bytes']==882*15*2+729*5*8
        t = np.array(raw['times'])
        assert t.shape==(300,2,3) and t.min()>0
        ns = np.median(t,2)+np.cumsum(raw['setup'])/150
        a,b = ns.mean(0)
        rows.append(dict(seed=seed,mean=[a,b],ratio=b/a,median=np.median(ns,0).tolist(),
                         low=ns.min(0).tolist(),high=ns.max(0).tolist()))
    ratios = [r['ratio'] for r in rows]
    status = 'PASS' if max(ratios)<=.9 else 'FAIL' if min(ratios)>.9 else 'UNCERTAIN'
    print(status,ratios,np.mean([r['mean'] for r in rows],0))
    save(root/'report.json',dict(status=status,rows=rows))
