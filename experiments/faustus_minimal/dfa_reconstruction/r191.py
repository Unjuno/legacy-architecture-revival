"""Allocate exactly 32 continuations from the block's initial loss vectors."""
import json,random,sys,time
from pathlib import Path
import numpy as np
from acquisition import acquire


def record(log,n,pool,key,updated,k):
    if n==48:
        log['loss'] = updated.tolist()


def allocate(loss,seed):
    order = np.random.default_rng(seed+500000).permutation(128)
    result = {}
    for arm in random.Random(seed).sample(list("RTML")+["4","9","19","49"],8):
        start = time.perf_counter_ns()
        if arm=='R':
            score = np.zeros(128,int)
        elif arm=='T':
            score = ((loss==loss.min(1,keepdims=True)).sum(1)>1).astype(int)
        elif arm=='M':
            pair = np.partition(loss,1,axis=1)[:,:2]
            score = pair[:,0]-pair[:,1]
        else:
            gap = loss-loss.min(1,keepdims=True)
            base,depth = (19,12) if arm=="L" else (int(arm),8)
            score = np.where(gap<=depth,base**np.maximum(depth-gap,0),0).sum(1)-base**depth
        chosen = order[np.argsort(-score[order],kind='stable')[:32]]
        elapsed = time.perf_counter_ns()-start
        result[arm] = dict(priority=score.tolist(),chosen=chosen.tolist(),ns=elapsed)
    return result


if __name__=='__main__':
    out = Path(sys.argv[1])
    acquire(out,sys.argv[2],19101,56,[189,190],record)
    losses = np.array([r['48']['loss'] for r in map(json.loads,(out/'runs.jsonl').open())])
    with (out/'allocation.json').open('x') as fh:
        json.dump([allocate(x,19101+i) for i,x in enumerate(np.split(losses,3))],fh)
