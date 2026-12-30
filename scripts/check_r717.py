"""Independent dense query replay and paired cost audit."""
import json
from itertools import combinations
from check_r709 import replay, PAIRS
from r710 import dense
from r715 import TEST, panels, np, Path, sys, save, noisy, LOG, SELF


def check(root, *, agreement=False):
    first = 71901 if agreement else 71701
    threshold = .005 if agreement else .01
    hits,timings,setup,offline = [],[],[],[]
    for seed in range(first,first+5):
        raw = json.loads((root/f'{seed}.json').read_text())
        old = json.loads(Path(f'results/r{(first-1)//100-2}/{seed-200}.json').read_text())
        w,b,_ = [np.array(a) for a in old['model']]
        u,d,_ = [np.array(a) for a in raw['model']]
        offline.append(raw['offline'])
        for (batch,rates,bags),(out,times) in zip(panels(seed,TEST),raw['data'],strict=True):
            _,ref = replay(batch,0,rates)
            obs = [noisy(rows,rates) for _,rows,_ in batch]
            counts = np.array([[y for _,y in row] for row in obs[:32]]).sum(1)
            extra = []
            for row in obs[:32]:
                for bag,y in row:
                    pairs = set(combinations(bag,2))
                    repeat = sum(i==j for i,j in pairs)
                    distinct = len({i for pair in pairs for i in pair})
                    extra.append(9+8*(distinct-1)+2*repeat+y)
            base = list(counts)
            augmented = base+extra
            if agreement:
                base = augmented
                best = []
                for row in obs[:32]:
                    observed = [(set(combinations(bag,2)),y) for bag,y in row]
                    scores = [sum((k in pairs)==y for pairs,y in observed) for k in PAIRS]
                    a = max(scores[i] for i in SELF)
                    bmax = max(v for i,v in enumerate(scores) if i not in SELF)
                    best.append(49+9*a+bmax)
                augmented = base+best
            x = np.maximum(w[:,base].sum(1)+b,1e-8)
            z2 = np.maximum(u[:,augmented].sum(1)+d,1e-8)
            v = np.exp(dense(obs[32:])@LOG)
            scores = [ref[2]]
            for z in (x/x.sum(),z2/z2.sum()):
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
            costs = raw['setup']
            setup.append(np.cumsum(costs if agreement else [costs[0],0,costs[1]])/150)
    h = np.array(hits).reshape(750,3,20,2)
    t = np.array(timings)
    assert t.shape==(750,3,3,2) and t.min()>0
    ns = np.median(t.sum(3),axis=2)+np.array(setup)
    diff = h[:,2]-h[:,1]
    d = diff[:,:,0].mean(1).reshape(125,6)
    rng = np.random.default_rng(first+98)
    samples = [d[np.arange(125)[:,None],rng.integers(6,size=(100,125,6))].mean((1,2))
               for _ in range(100)]
    lo,hi = np.quantile(samples,[.025,.975])
    status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=threshold else
              'FAIL' if hi<threshold else 'UNCERTAIN')
    loss = (h[:,0,:,0]-h[:,2,:,0]).mean()
    if agreement:
        gaps = (h[:,0,:,0]-h[:,2,:,0]).mean(1).reshape(125,6)
        rng = np.random.default_rng(71998)
        draws = [gaps[np.arange(125)[:,None],rng.integers(6,size=(100,125,6))].mean((1,2))
                 for _ in range(100)]
        print("Exploratory loss interval",np.quantile(draws,[.025,.975]))
    ratio = ns[:,2].mean()/ns[:,0].mean()
    report = dict(offline_mean_ns=np.mean(offline,0).tolist(),hits=h.sum((0,2)).tolist(),flips=[(diff==i).sum((0,1)).tolist() for i in (1,-1,0)],
                  mean_ns=ns.mean(0).tolist(),stage_medians_ns=np.median(t,axis=(0,2)).tolist(),
                  range_ns=[ns.min(0).tolist(),ns.max(0).tolist()],median_ns=np.median(ns,0).tolist(),
                  delta=diff[:,:,0].mean(),ratio_vs_exact=ratio,loss_vs_exact=loss,
                  interval=[lo.tolist(),hi.tolist()],status=status)
    print(report)
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
