"""Check posterior summaries via beta integrals and replay every firing."""
from itertools import combinations
import json
from check_r709 import replay, PAIRS
from check_r707 import exact
from check_r712 import infer
from r710 import dense
from r713 import panels, noisy, inputs, context, np, Path, sys, save, SELF, OTHER, LOG


def check(root):
    hits = []
    for seed in range(71301,71306):
        raw = json.loads((root/f'{seed}.json').read_text())
        old = json.loads(Path(f'results/r712/{seed-100}.json').read_text())
        models = [[np.array(w) for w in m] for m in [old['models'][1],raw['model']]]
        for (batch,rates,bags),(x,out) in zip(panels(seed),raw['data'],strict=True):
            w,ref = replay(batch,0,rates)
            c = dense([noisy(rows,rates) for _,rows,_ in batch])
            v = np.exp(c[:32]@LOG)
            p = np.array([exact(row) for row in np.log(
                v[:,SELF].mean(1)/v[:,OTHER].mean(1)).T])
            assert np.allclose(x,np.r_[w*p,w*(1-p),np.zeros(10)],atol=1e-10,rtol=0)
            scores = [infer(m,inputs(c[32:],z)).reshape(20,15)
                      for m,z in zip(models,[context(c[:32]),x])]
            for rows,(keys,fired) in zip(scores+[ref[2]],out,strict=True):
                assert len(keys)==len(fired)==20
                for i,(key,seen,order) in enumerate(batch[32:]):
                    assert all(bag!=bags[i] for bag,_,_ in seen)
                    pick = max(order,key=rows[i].round(10).__getitem__)
                    pairs = set(combinations(bags[i],2))
                    assert pick==keys[i] and (PAIRS[pick] in pairs)==fired[i]
                    hits.append([int(key==pick),int((PAIRS[key] in pairs)==fired[i])])
    h = np.array(hits).reshape(750,3,20,2)
    diff = h[:,1]-h[:,0]
    d = diff[:,:,0].mean(1).reshape(125,6)
    rng = np.random.default_rng(71399)
    samples = [d[np.arange(125)[:,None],rng.integers(6,size=(100,125,6))].mean((1,2))
               for _ in range(100)]
    lo,hi = np.quantile(samples,[.025,.975])
    status = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=.01 else
              'FAIL' if hi<.01 else 'UNCERTAIN')
    report = dict(hits=h.sum((0,2)).tolist(),delta=d.mean(),interval=[lo,hi],
                  seed_delta=d.reshape(5,-1).mean(1).tolist(),
                  flips=[(diff==i).sum((0,1)).tolist() for i in (1,-1,0)],status=status)
    print(report)
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
