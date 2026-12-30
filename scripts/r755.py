"""Propose all-negative paths. MILP is only a candidate generator."""
from time import perf_counter
import numpy as np
from scipy.optimize import milp, LinearConstraint
from r754 import build, reject, keys, masks, Path, json, sys


def propose(seed, length, singles):
    rng = np.random.default_rng(seed)
    a = np.array([[m >> i & 1 for m in masks] for i in range(len(keys))])
    # Cover every key once and leave at most a bounded number of singleton hits.
    mat = np.hstack([a, np.eye(35)])
    constraints = [LinearConstraint(mat,2,np.inf),
                   LinearConstraint(np.r_[np.ones(126),np.zeros(35)],length,length),
                   LinearConstraint(np.r_[np.zeros(126),np.ones(35)],0,singles)]
    result = milp(rng.random(161), integrality=1,
                  bounds=(0,np.r_[np.full(126,2),np.ones(35)]),
                  constraints=constraints,options={'node_limit':1000,'mip_rel_gap':1.0})
    if result.x is None:
        return []
    ids = np.repeat(np.arange(126),np.rint(result.x[:126]).astype(int))
    rng.shuffle(ids)
    return ids.tolist()


def run(length, singles, keep, trials):
    with (Path(sys.argv[1])/'search.jsonl').open('x') as f:
        for seed in range(trials):
            start = perf_counter()
            spine = propose(seed, length, singles)
            row = dict(seed=seed, spine=spine, proposal_s=perf_counter()-start)
            if spine:
                stats, tree = build(16, False, reject, spine[:keep])
                if stats['status'] == 'FAIL':
                    stats['status'] = 'SPINE_FAIL'
                row.update(stats)
            else:
                tree = None
                row.update(status='NO_PROPOSAL')
            print(row,flush=True)
            print(json.dumps(dict(row,tree=tree)),file=f,flush=True)
            if tree is not None:
                break


if __name__ == '__main__':
    run(13, 8, 13, 20)
