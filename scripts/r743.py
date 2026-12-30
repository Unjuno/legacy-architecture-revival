"""Transfer the frozen R737 proposal distribution to ternary collision rules."""
from itertools import combinations_with_replacement, combinations
import json
from r729 import BAGS
from r737 import (N, METHODS, expand, FIRST, RATES, propose, features, scores,
                  cache, compile_policy, np, Path, save, now, sys)

KEYS = list(combinations_with_replacement(range(5),3))


def compile_triple(key):
    if type(key) is not int or not 0<=key<len(KEYS):
        raise ValueError('invalid triple ID')
    pattern = KEYS[key]

    def events(shapes):
        return [ids for ids in combinations(range(len(shapes)),3)
                if tuple(sorted(shapes[i] for i in ids))==pattern]
    return events


def prepare():
    rules = [compile_triple(i) for i in range(len(KEYS))]
    truth = np.array([[bool(f(bag)) for f in rules] for bag in BAGS])
    m,a = np.rint(20*np.array(RATES)).astype(np.int64).T
    pos = np.where(truth[:,:,None],20-m,a)
    prefix = np.ones((1,len(KEYS),5),dtype=np.int64)
    for idx in FIRST:
        prefix = expand(prefix,pos[idx])
    return truth,pos,prefix


def run(seed):
    training = json.loads(Path(f'results/r737/{seed-650}.json').read_text())['training']
    ratio = (np.array(training['chosen'])+1)/(np.array(training['offered'])+1)
    arms = {}
    jobs = [(a,n) for a in METHODS for n in N]
    for r in range(3):
        for j in range(len(jobs)):
            name,n = jobs[(seed+j+3*r)%len(jobs)]
            start = now()
            truth,pos,prefix = prepare()
            if n>1:
                _,table = cache(pos,prefix)
            mid = now()
            bags = propose(seed,n,name,truth,prefix,ratio)
            proposed = now()
            best = scores(truth,table,bags).argmax(1) if n>1 else np.zeros(16,dtype=int)
            selected = now()
            policy = compile_policy(pos,prefix,bags[np.arange(16),best])
            end = now()
            rec = arms.setdefault(f'{name}_{n}',dict(policy=policy,indices=best.tolist(),times=[]))
            assert rec['policy']==policy
            rec['times'].append([mid-start,proposed-mid,selected-proposed,end-selected])
    bins = features(truth,prefix)[1]
    unseen = np.array(training['offered'])[bins]==0
    return dict(training_ns=training['ns'],unsupported=int(unseen.sum()),arms=arms)


if __name__=='__main__':
    for seed in range(74351,74356):
        save(Path(sys.argv[1])/f'{seed}.json',run(seed))
