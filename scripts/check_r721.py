"""Independent dense query replay and paired cost audit."""
import json
from itertools import combinations
from check_r709 import replay, PAIRS
from r710 import dense
from r715 import panels, np, Path, sys, save, noisy, LOG, SELF


from check_r717 import bins
from r721 import SHIFT


def audit(batch,rates,bags,out,hits,w,b,neural=None,extra=None):
    _,ref = replay(batch,0,rates)
    obs = [noisy(rows,rates) for _,rows,_ in batch]
    _,base = bins(obs,True)
    x = np.maximum(w[:,base].sum(1)+b,1e-8)
    zs = [x/x.sum()]
    if extra is not None:
        zs.append(extra(obs,base))
    if neural is not None:
        mean,scale,h,v2,c,d = neural
        z2 = np.maximum(np.maximum(0,((np.bincount(base,minlength=130)-mean)/scale)@h+c)@v2+d,1e-8)
        zs.append(z2/z2.sum())
    v = np.exp(dense(obs[32:])@LOG)
    scores = [ref[2]]
    for z in zs:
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


def check(root):
    first = 72101
    hits,timings,setup,offline = [],[],[],[]
    for seed in range(first,first+5):
        raw = json.loads((root/f'{seed}.json').read_text())
        old = json.loads(Path(f'results/r719/{seed-200}.json').read_text())
        w,b,_ = [np.array(a) for a in old['model']]
        neural = [np.array(a) for a in raw['model']]
        offline.append(raw['offline'])
        for (batch,rates,bags),(out,times) in zip(panels(seed,SHIFT),raw['data'],strict=True):
            audit(batch,rates,bags,out,hits,w,b,neural)
            timings.append(times)
            costs = raw['setup']
            setup.append([costs[0],sum(costs),sum(costs)])
    h = np.array(hits).reshape(750,3,20,2)
    t = np.array(timings)
    assert t.shape==(750,3,3,2) and t.min()>0
    ns = np.median(t.sum(3),axis=2)+np.array(setup)/150
    diff = h[:,1:2]-h[:,[0,2]]
    stats = np.column_stack((diff[:,:,:,0].mean(2),ns[:,:2])).reshape(125,6,4)
    rng = np.random.default_rng(72199)
    samples = []
    for _ in range(100):
        a,b,c,d = stats[np.arange(125)[:,None],rng.integers(6,size=(100,125,6))].mean((1,2)).T
        samples.extend(zip(a,b,d/c))
    lo,hi = np.quantile(samples,[1/120,119/120],axis=0)
    status = ('UNCERTAIN' if (lo==hi).any() else
              'PASS' if min(lo[:2])>=-.01 and hi[2]<=.90 else
              'FAIL' if min(hi[:2])<-.01 or lo[2]>.90 else 'UNCERTAIN')
    report = dict(offline_ns=np.mean(offline,0).tolist(),hits=h.sum((0,2)).tolist(),
                  by_rate=h.reshape(5,5,5,6,3,20,2).sum((0,1,3,5)).tolist(),
                  flips=[(diff==i).sum((0,2)).tolist() for i in (1,-1,0)],
                  mean_ns=ns.mean(0).tolist(),median_ns=np.median(ns,0).tolist(),
                  range_ns=[ns.min(0).tolist(),ns.max(0).tolist()],
                  delta=diff.mean((0,2)).tolist(),ratio=ns[:,1].mean()/ns[:,0].mean(),
                  interval=[lo.tolist(),hi.tolist()],status=status)
    print(report)
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
