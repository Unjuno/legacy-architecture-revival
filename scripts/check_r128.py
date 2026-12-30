"""Independent dense replay of packed R128 results."""
import json
from pathlib import Path
import random
import sys
import numpy as np

sys.path.insert(0,'experiments/faustus_minimal/dfa_reconstruction')
import r110_family_generalization as m

root = Path(sys.argv[1])
cat = m.build_catalog()
cols = m.outcome_table(cat)[2].T.copy()
excluded = set()
for path in [Path('results/r122/tasks.jsonl'), *Path('results/r123').glob('*.jsonl'),
             *Path('results/r124').glob('*.jsonl')]:
    excluded.update(json.loads(line)['target'] for line in open(path))
for s in range(12301,12304):
    excluded.update(json.loads(Path(f'results/r123/{s}.fit').read_text())[0])
pool = [i for i in range(len(cat)) if i not in excluded]
report = {}
for seed in (12801,12802,12803):
    targets = random.Random(seed).sample(pool,256)
    block = report[seed] = {}
    ix = np.random.default_rng(seed).integers(256,size=(10000,256))
    for k in (128,16,32,64):
        data = json.loads((root/f'{seed}-{k}.json').read_text())
        assert (seed,k)==(data['seed'],data['k'])
        rows = data['rows']
        assert [r[0] for r in rows]==targets
        for i,(idx,chosen,trace,ns) in enumerate(rows):
            key = seed*1000+i
            initial = random.Random(key).sample(range(511),12)
            noise = random.Random(key+900000000)
            loss = np.zeros(len(cat),np.uint8)
            assert len(trace)==24 and len(ns)==3 and min(ns)>0
            for step,(q,y) in enumerate(trace):
                if step<12:
                    assert q==initial[step]
                else:
                    ids = loss.argsort(kind='stable')[:k]
                    options = np.flatnonzero(cols[:,ids[0]]!=cols[:,ids[1]])
                    p = cols[np.ix_(options,ids)].mean(axis=1)
                    assert q==options[(p*(1-p)).argmax()]
                assert y==(int(cols[q,idx]) ^ int(noise.random()<.05))
                loss += cols[q]^y
            assert chosen==loss.argmin()
            assert m.equivalent(cat[idx][:2],cat[chosen][:2])==(idx==chosen)
        hit = np.array([int(r[0]==r[1]) for r in rows])
        times = np.array([sorted(r[3])[1] for r in rows])
        rec = block[k] = dict(correct=int(hit.sum()),median_ms=np.median(times)/1e6,
                              rss_kib=data['rss_kib'])
        if k==128:
            ref,baseline = hit,times
            continue
        for name,v,fn in [('accuracy',hit-ref,np.mean),('ratio',baseline/times,np.median)]:
            rec[name] = [fn(v),*np.quantile(fn(v[ix],axis=1),[.025,.975])]
flags = []
for b in report.values():
    c = b[32]
    flags.append((c['accuracy'][1]>=-.01 and c['ratio'][1]>=2,
                  c['accuracy'][2]<-.01 or c['ratio'][2]<2,
                  c['rss_kib']<=b[128]['rss_kib']))
passed,failed,memory = map(list,zip(*flags))
report['decision'] = ('PASS' if all(passed) and all(memory) else
                      'FAIL' if any(failed) or not any(memory) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
