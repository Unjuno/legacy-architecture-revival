"""Learn proposal weights from nonidentifying probe panels."""
from r735 import prepare, cache, np, Path, sys, save, now, compile_policy
from r733 import expand, FIRST

N = (1,16,236)
METHODS = ('uniform','balance','learned')


def features(truth,prefix):
    mass = prefix.sum(2)
    fired = mass@truth.T
    total = mass.sum(1,keepdims=True)
    return fired/total,10*truth.sum(1,dtype=np.int64)+10*fired//total


def scores(truth,table,bags):
    codes = np.array([8,4,2,1],dtype=np.uint8)@truth[bags]
    return table[np.arange(16)[:,None,None],np.arange(truth.shape[1]),codes].max(2).sum(2)


def train(seed):
    start = now()
    pos,ref = prepare()
    truth,_ = cache(pos,ref)
    rng = np.random.default_rng(seed+100000)
    offered = np.zeros(160,dtype=np.int64)
    chosen = offered.copy()
    panels = []
    while len(panels)<128:
        first = rng.integers(126,size=4)
        if np.unique(np.array([8,4,2,1])@truth[first]).size==15:
            continue
        panels.append(first.tolist())
        prefix = np.ones((1,15,5),dtype=np.int64)
        for idx in first:
            prefix = expand(prefix,pos[idx])
        _,table = cache(pos,prefix)
        _,bins = features(truth,prefix)
        bags = rng.integers(126,size=(16,64,4))
        winners = scores(truth,table,bags).argmax(1)
        ids = bins[np.arange(16)[:,None,None],bags]
        offered += np.bincount(ids.ravel(),minlength=160)
        chosen += np.bincount(ids[np.arange(16),winners].ravel(),minlength=160)
    ratio = (chosen+1)/(offered+1)
    return ratio,dict(first=panels,offered=offered.tolist(),chosen=chosen.tolist(),ns=now()-start)


def propose(seed,n,method,truth,prefix,ratio):
    if method=='uniform':
        return np.stack([np.random.default_rng([seed,i]).integers(126,size=(n,4))
                         for i in range(16)])
    p,bins = features(truth,prefix)
    weights = p*(1-p) if method=='balance' else ratio[bins]
    assert np.all(weights>0)
    cdf = weights.cumsum(1)
    cdf /= cdf[:,-1:]
    return np.stack([np.searchsorted(row,np.random.default_rng([seed,i]).random((n,4)),side='right')
                     for i,row in enumerate(cdf)])


def run(seed):
    ratio,training = train(seed)
    arms = {}
    jobs = [(name,n) for name in METHODS for n in N]
    for r in range(3):
        for j in range(len(jobs)):
            method,n = jobs[(seed+j+3*r)%len(jobs)]
            start = now()
            pos,prefix = prepare()
            if n==1:
                truth = (pos[:,:,0]==16).astype(np.uint8)
            else:
                truth,table = cache(pos,prefix)
            ready = now()
            bags = propose(seed,n,method,truth,prefix,ratio)
            proposed = now()
            best = scores(truth,table,bags).argmax(1) if n>1 else np.zeros(16,dtype=int)
            choices = bags[np.arange(16),best]
            selected = now()
            policy = compile_policy(pos,prefix,choices)
            end = now()
            rec = arms.setdefault(f'{method}_{n}',dict(policy=policy,indices=best.tolist(),times=[]))
            assert rec['policy']==policy
            rec['times'].append([ready-start,proposed-ready,selected-proposed,end-selected])
    return dict(training=training,arms=arms)


if __name__=='__main__':
    for seed in range(73701,73706):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
