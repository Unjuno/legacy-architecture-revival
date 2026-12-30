"""Compare whole-batch MAP search and sequential greedy on a shared kernel."""
from r729 import BAGS, FIRST, RATES, RULES, facts, np, now, Path, sys, save
from r732 import batches

ARMS = (0,1,236,504)


def expand(weights,pos):
    return np.stack((weights*(20-pos),weights*pos),axis=-3).reshape(
        *np.broadcast_shapes(weights.shape,pos.shape)[:-3],-1,*weights.shape[-2:])


def prepare():
    truth = np.array([[bool(rule(facts(bag))) for rule in RULES] for bag in BAGS])
    m,a = np.rint(20*np.array(RATES)).astype(np.int64).T
    pos = np.where(truth[:,:,None],20-m,a)
    w = np.ones((1,15,5),dtype=np.int64)
    for bag in FIRST:
        w = expand(w,pos[bag])
    return pos,w


def score(w):
    return w.sum(-1).max(-1).sum(-1)


def search(pos,prefix,seed,n):
    selected,indices = [],[]
    if not n:
        w = prefix[:,None]
        for _ in range(4):
            candidate = expand(w[:,None],pos[:,None])
            pick = score(candidate).argmax(1)
            selected.append(pick)
            w = candidate[np.arange(16),pick]
        return np.stack(selected,axis=1),indices
    for i,row in enumerate(prefix):
        rng = np.random.default_rng([seed,i])
        probes = rng.integers(len(BAGS),size=(n,4))
        w = np.broadcast_to(row,(n,1,15,5))
        for ids in probes.T:
            w = expand(w,pos[ids,None])
        best = int(score(w).argmax())
        selected.append(probes[best])
        indices.append(best)
    return np.array(selected),indices


def compile_policy(pos,prefix,choices):
    nodes = [k for i,k in enumerate(FIRST) for _ in range(1<<i)]
    w = prefix[:,None]
    for i,ids in enumerate(choices.T):
        nodes.extend(np.repeat(ids,1<<i).tolist())
        w = expand(w,pos[ids,None])
    totals = w.reshape(256,*prefix.shape[-2:]).sum(2)
    masks = (totals==totals.max(1,keepdims=True))@(1<<np.arange(prefix.shape[1]))
    return [batches(nodes,(4,4)),masks.tolist()]


def run(seed):
    start = now()
    pos,prefix = prepare()
    setup = now()-start
    records = {}
    for j in range(3):
        for i in range(4):
            n = ARMS[(seed+i+j)%4]
            start = now()
            choices,indices = search(pos,prefix,seed,n)
            mid = now()
            policy = compile_policy(pos,prefix,choices)
            end = now()
            rec = records.setdefault(str(n),dict(times=[],policy=policy,indices=indices))
            assert rec['policy']==policy
            rec['times'].append([mid-start,end-mid])
    return dict(setup=setup,arms=records)


if __name__=='__main__':
    for seed in range(73301,73306):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
