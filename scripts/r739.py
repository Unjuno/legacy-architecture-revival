"""Sequentially downweight probes that have similar firing signatures."""
import json
from r737 import (features, scores, propose, N, prepare, cache, np, Path, sys,
                  save, now, compile_policy)

ARMS = ('balance','learned','balance_div','learned_div')


def diverse(seed,n,method,truth,prefix,ratio):
    p,bins = features(truth,prefix)
    base = p*(1-p) if method=='balance' else ratio[bins]
    size = truth.sum(1,dtype=np.int16)
    dist = size[:,None]+size-2*(truth@truth.T)
    penalty = np.minimum(dist,15-dist)
    uniforms = np.stack([np.random.default_rng([seed,i]).random((n,4)) for i in range(16)])
    weights = np.repeat(base[:,None,:],n,axis=1)
    bags = np.empty((16,n,4),dtype=int)
    for j in range(4):
        cdf = weights.cumsum(2)
        assert np.all(cdf[:,:,-1]>0)
        pick = (cdf<=uniforms[:,:,j,None]*cdf[:,:,-1:]).sum(2)
        bags[:,:,j] = pick
        if j<3:
            weights *= penalty[pick]
    return bags


def run(seed,fit=None,jobs=None):
    if fit is None:
        fit = seed-200
    training = json.loads(Path(f'results/r737/{fit}.json').read_text())['training']
    ratio = (np.array(training['chosen'])+1)/(np.array(training['offered'])+1)
    arms = {}
    if jobs is None:
        jobs = [(name,n) for name in ARMS for n in N]
    for r in range(3):
        for j in range(len(jobs)):
            name,n = jobs[(seed+j+max(1,len(jobs)//3)*r)%len(jobs)]
            method = name.split('_')[0]
            sampler = diverse if name.endswith('_div') else propose
            start = now()
            pos,prefix = prepare()
            if n==1:
                truth = (pos[:,:,0]==16).astype(np.uint8)
            else:
                truth,table = cache(pos,prefix)
            ready = now()
            bags = sampler(seed,n,method,truth,prefix,ratio)
            proposed = now()
            best = scores(truth,table,bags).argmax(1) if n>1 else np.zeros(16,dtype=int)
            choices = bags[np.arange(16),best]
            selected = now()
            policy = compile_policy(pos,prefix,choices)
            end = now()
            rec = arms.setdefault(f'{name}_{n}',dict(policy=policy,indices=best.tolist(),times=[]))
            assert rec['policy']==policy
            rec['times'].append([ready-start,proposed-ready,selected-proposed,end-selected])
    return dict(training_ns=training['ns'],arms=arms)


if __name__=='__main__':
    for seed in range(73901,73906):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
