"""Precompute joint masses indexed by prefix, key, truth code and answer code."""
from r733 import prepare, search, compile_policy, np, Path, sys, save, now, batches, RATES
from r729 import build

SIZES = (1,4,8,16,32,64,128,236,504)


def cache(pos,prefix):
    miss,alarm = np.rint(20*np.array(RATES)).astype(np.int64).T
    truth = (pos[:,:,0]==20-miss[0]).astype(np.uint8)
    codes = np.arange(16)
    likelihood = np.ones((16,16,5),dtype=np.int64)
    for bit in (1,2,4,8):
        yes = np.where((codes&bit)[:,None],20-miss,alarm)
        likelihood *= np.where((codes&bit)[None,:,None],yes[:,None],20-yes[:,None])
    mass = (prefix.reshape(-1,5)@likelihood.reshape(-1,5).T).reshape(16,prefix.shape[1],16,16)
    return truth,mass


def fast(truth,mass,seed,n):
    probes = np.stack([np.random.default_rng([seed,i]).integers(126,size=(n,4))
                       for i in range(16)])
    codes = np.array([8,4,2,1],dtype=np.uint8)@truth[probes]
    values = mass[np.arange(16)[:,None,None],np.arange(15),codes]
    best = values.max(2).sum(2).argmax(1)
    return probes[np.arange(16),best],best.tolist()


def run(seed):
    records = {str(n):dict(cached=[],plain=[]) for n in SIZES}
    greedy = []
    for r in range(3):
        for j in range(len(SIZES)+1):
            i = (j+seed+r)%(len(SIZES)+1)
            if i==len(SIZES):
                start = now()
                _,policies,cost = build([(4,4)])
                nodes,masks = policies[0]
                policy = [batches(nodes,(4,4)),masks]
                elapsed = now()-start
                greedy.append([cost[0],elapsed-cost[0]])
                continue
            n = SIZES[i]
            rec = records[str(n)]
            for k in range(2):
                cached = (seed+r+i+k)%2
                start = now()
                pos,prefix = prepare()
                mid = now()
                if cached:
                    truth,mass = cache(pos,prefix)
                ready = now()
                choices,indices = fast(truth,mass,seed,n) if cached else search(pos,prefix,seed,n)
                selected = now()
                result = compile_policy(pos,prefix,choices)
                end = now()
                assert rec.setdefault('policy',result)==result
                assert rec.setdefault('indices',indices)==indices
                rec['cached' if cached else 'plain'].append(
                    [mid-start,ready-mid,selected-ready,end-selected])
    return dict(arms=records,greedy=greedy,policy=policy,payload=truth.nbytes+mass.nbytes)


if __name__=='__main__':
    for seed in range(73501,73506):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
