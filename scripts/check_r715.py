"""Independent dense query replay and paired cost audit."""
import json
from itertools import combinations
from check_r709 import replay, PAIRS
from r710 import dense
from r715 import TEST, panels, np, Path, sys, save, noisy, LOG, SELF


def check(root):
    hits,timings,setup,offline = [],[],[],[]
    for seed in range(71501,71506):
        raw = json.loads((root/f'{seed}.json').read_text())
        w,b,avg = [np.array(a) for a in raw['model']]
        offline.append(raw['offline'])
        for (batch,rates,bags),(out,times) in zip(panels(seed,TEST),raw['data'],strict=True):
            _,ref = replay(batch,0,rates)
            obs = [noisy(rows,rates) for _,rows,_ in batch]
            counts = np.array([[y for _,y in row] for row in obs[:32]]).sum(1)
            x = np.maximum(w[:,counts].sum(1)+b,1e-8)
            v = np.exp(dense(obs[32:])@LOG)
            scores = [ref[2]]
            for z in (x/x.sum(),avg):
                assert np.isclose(z.sum(),1)
                prior = np.array([z[:5]/5 if i in SELF else z[5:]/10 for i in range(15)])
                scores.append(np.log((v*prior).sum(2)))
            for rows,(keys,fired) in zip(scores,out,strict=True):
                assert len(keys)==len(fired)==20
                for i,(key,seen,order) in enumerate(batch[32:]):
                    assert all(bag!=bags[i] for bag,_,_ in seen)
                    pick = max(order,key=rows[i].round(10).__getitem__)
                    pairs = set(combinations(bags[i],2))
                    assert pick==keys[i] and (PAIRS[pick] in pairs)==fired[i]
                    hits.append([int(key==pick),int((PAIRS[key] in pairs)==fired[i])])
            timings.append(times)
            setup.append(raw['setup']/150)
    h = np.array(hits).reshape(750,3,20,2)
    t = np.array(timings)
    assert t.shape==(750,3,3,2) and t.min()>0
    ns = np.median(t.sum(3),axis=2)+np.array(setup)[:,None]
    diff = h[:,1]-h[:,0]
    stats = np.column_stack([diff[:,:,0].mean(1),ns[:,[1,0]]]).reshape(125,6,3)
    rng = np.random.default_rng(71599)
    samples = []
    for _ in range(100):
        a,b,c = stats[np.arange(125)[:,None],rng.integers(6,size=(100,125,6))].mean((1,2)).T
        samples.extend(zip(a,b/c))
    lo,hi = np.quantile(samples,[.0125,.9875],axis=0)
    status = ('UNCERTAIN' if (lo==hi).any() else
              'PASS' if lo[0]>=-.01 and hi[1]<=.90 else
              'FAIL' if hi[0]<-.01 or lo[1]>.90 else 'UNCERTAIN')
    report = dict(offline_mean_ns=np.mean(offline,0).tolist(),hits=h.sum((0,2)).tolist(),flips=[(diff==i).sum((0,1)).tolist() for i in (1,-1,0)],
                  mean_ns=ns.mean(0).tolist(),stage_medians_ns=np.median(t,axis=(0,2)).tolist(),
                  range_ns=[ns.min(0).tolist(),ns.max(0).tolist()],median_ns=np.median(ns,0).tolist(),
                  delta=diff[:,:,0].mean(),ratio=ns[:,1].mean()/ns[:,0].mean(),
                  interval=[lo.tolist(),hi.tolist()],status=status)
    print(report)
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
