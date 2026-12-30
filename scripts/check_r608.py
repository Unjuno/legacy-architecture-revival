"""Independent mask and schedule audit plus R608 paired summaries."""
from functools import lru_cache
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
from r608 import arms, seeds, sizes, schedules, plan, load_db


def audit(root,archive):
    lemmas,graph,_ = load_db(archive)
    keys = sorted(lemmas)
    @lru_cache(None)
    def ancestors(u):
        return {u}.union(*(ancestors(v) for v in graph[u]))

    with gzip.open(root/'runs.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    mapping = {(r['seed'],r['n'],r['mode']):r for r in rows}
    assert len(mapping)==len(rows)==32
    for seed in seeds:
        for n in sizes:
            online = plan(keys,seed,n,'online')
            grouped = plan(keys,seed,n,'grouped')
            assert len(online)==17 and len(grouped)==5
            assert len(online[0][1])==n
            for v,words in grouped:
                assert words==[w for u,batch in online if u==v for w in batch]
            if n==256:
                assert all(a==b[:256] for (_,a),(_,b) in zip(online,plan(keys,seed,4096,'online'),strict=True))
            gold = {}
            for v,batch in online:
                ids = [lemmas[w][0] for w in v]
                for word in batch:
                    reached = set().union(*(ancestors(u) for u in lemmas[word]))
                    gold[v,word] = sum(16>>i for i,u in enumerate(ids) if u in reached)
            for mode,batches in zip(schedules,[online,grouped]):
                row = mapping[seed,n,mode]
                assert row['output']==[bytes(gold[v,w] for w in words).hex() for v,words in batches]

    report = {}
    contrasts = []
    for n in sizes:
        for mode in schedules:
            stats = report[mode+str(n)] = {}
            totals = {}
            for arm in arms:
                raw = np.array([mapping[s,n,mode][arm][0] for s in seeds])/1e6
                assert raw.shape==(8,3,4) and raw.min()>0
                assert (raw[:,:,0]+raw[:,:,1]<raw[:,:,2]).all()
                typical = np.median(raw,axis=1)
                totals[arm] = typical[:,2]
                stats[arm] = dict(mean_ms=typical.mean(0).tolist(),
                                  range_ms=np.quantile(raw,[0,.5,1],axis=(0,1)).tolist())
                print(mode,n,arm,np.round(typical.mean(0),2))
            if mode=='online':
                ratio = totals['shared']/totals['sets']
                saving = 1-(ratio if n==256 else 1/ratio)
                rad = t.ppf(.9875,7)*saving.std(ddof=1)/np.sqrt(8)
                contrasts.append([saving.mean()-rad,saving.mean(),saving.mean()+rad])
    report['intervals'] = contrasts
    report['status'] = ('PASS' if min(a for a,b,c in contrasts)>=.2 else
                        'FAIL' if min(c for a,b,c in contrasts)<.2 else 'UNCERTAIN')
    print(report['status'],contrasts)
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==report
    else:
        path.write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
