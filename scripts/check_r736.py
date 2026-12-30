"""Integrate Bernoulli paths under independent uniform half-interval priors."""
from itertools import combinations
from math import comb
import numpy as np
from r736 import policies, tasks, Path, save, sys, json
from r730 import coefficients, SCALE, Fraction
from check_r729 import TRUTH, PAIRS


def moment(errors,correct):
    return sum((-1)**j*comb(correct,j)*Fraction(1,(errors+j+1)*2**(errors+j))
               for j in range(correct+1))


def expected(policy):
    (first,second),masks = policy
    nodes = [v for i,v in enumerate(first[0]) for _ in range(2**i)]
    nodes.extend(s[i] for i in range(4) for s in second for _ in range(2**i))
    poly = coefficients(nodes,masks)
    return sum(n*moment(fp,tn)*moment(fn,tp) for (tn,fp,fn,tp),n in poly.items())/(15*SCALE)


def check(root):
    hits,means = [],[]
    for seed in range(73601,73606):
        arms = policies(seed)
        means.append([float(expected(p)) for p in arms])
        data = json.loads((root/f'{seed}.json').read_text())
        for task,(target,valid,out) in zip(tasks(seed),data,strict=True):
            key,m,a,draws,order,shapes,dest = task
            active = {tuple(sorted((shapes[i],shapes[j]))) for i,j in combinations(range(32),2)
                      if dest[i]==dest[j]}
            assert target==key and valid==(PAIRS[key] in active)
            for ((first,second),masks),(leaf,pick,exact) in zip(arms,out,strict=True):
                prefix = 0
                for i,u in enumerate(draws):
                    bag = first[0][i] if i<4 else second[prefix>>(i-4)][i-4]
                    y = bool(TRUTH[bag,key])
                    prefix = prefix*2+int(y^(u<(m if y else a)))
                assert prefix==leaf and pick==next(k for k in order if masks[leaf]&(1<<k))
                assert exact==(pick==key or (not valid and PAIRS[pick] not in active))
                hits.append([int(pick==key),valid,valid*exact,exact])
    h = np.array(hits).reshape(5,500,15,2,4)
    diff = h[:,:,:,1]-h[:,:,:,0]
    stats = np.stack((diff[:,:,:,0],diff[:,:,:,2],h[:,:,:,0,1]),axis=-1).sum(2)
    rng = np.random.default_rng(73699)
    samples = []
    for _ in range(100):
        x,y,z = stats[np.arange(5)[:,None],rng.integers(500,size=(100,5,500))].sum((1,2)).T
        assert z.min()>0
        samples.extend(zip(x/37500,y/z))
    lo,hi = np.quantile(samples,[.0125,.9875],axis=0)
    status = ('UNCERTAIN' if (lo==hi).any() else 'PASS' if min(lo)>=.01
              else 'FAIL' if min(hi)<.01 else 'UNCERTAIN')
    report = dict(hits=h.sum((0,1,2)).tolist(),expected=means,
                  flips=[(diff==i).sum((0,1,2)).tolist() for i in (1,-1,0)],
                  interval=[lo.tolist(),hi.tolist()],status=status)
    print(report,np.mean(means,0))
    save(root/'report.json',report)


if __name__=='__main__':
    check(Path(sys.argv[1]))
