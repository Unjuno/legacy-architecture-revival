"""Integrate self-hit error under the known R854 population."""
from itertools import combinations,product
from math import prod
from check_r898 import Path,sys,json,np,arms,panels,records,rates


def probability(z,p,degrees):
    # latent x type x cutoff. All common factors cancel.
    compatible = np.array([[all(not b or (d>=k)==(b>0) for d,b in enumerate(row,1))
                            for k in range(1,7)] for row in z])
    joint = (1-p+6*p*np.eye(6))[:,None,:]*compatible
    likelihood = joint.sum(2)
    weights = likelihood.prod(1)
    hits = np.arange(1,7)<=np.array(degrees)[:,None]
    return weights@((joint*hits).sum(2)/likelihood)/weights.sum()


def test():
    z = [[-1,0,0,1,1],[0,-1,0,1,1]]
    for p in rates:
        w = np.zeros(3)
        for latent,a,b in product(range(1,7),repeat=3):
            if 2<=a<=4 and 3<=b<=4:
                w += np.array([a<=2,b<=3,1])*prod(
                    (1-p)/6+p*(v==latent) for v in (a,b))
        np.testing.assert_allclose(probability(z,p,[2,3]),w[:2]/w[2])


def integrate(root,arms,study,counts):
    test()
    rows = records(root,'runs')
    total = np.zeros((5,8))
    realized = np.zeros((5,7),int)
    for seed in range(study*1000+1,study*1000+25):
        for p,i,q,jobs in panels(seed):
            r = next(rows)
            assert (r['seed'],r['rate'],r['i'])==(seed,p,i)
            idx = rates.index(p)
            triples = [(j,u,v,w) for j,(u,v,w) in enumerate(q) if u==v or v==w]
            for n,((ks,z),x) in enumerate(jobs):
                degrees = [0]*12
                edges = set()
                for (u,v),bit in zip(combinations(range(12),2),x,strict=True):
                    if bit:
                        degrees[u] += 1
                        degrees[v] += 1
                        edges.add((u,v))
                prob = probability(z,p,degrees)
                masks = [r['outputs'][a][n][1] for a in arms]
                active = [0]*12
                for j,u,v,w in triples:
                    if (u,w) in edges:
                        assert all((m>>j)&1 for m in masks)
                    else:
                        active[v] |= 1<<j
                total[idx,0] += len(triples)
                realized[idx,0] += len(triples)
                for v,m in enumerate(active):
                    size = m.bit_count()
                    if not size:
                        continue
                    h = min(1.,max(0.,prob[v]))
                    total[idx,1] += size*min(h,1-h)
                    for a,mask in enumerate(masks):
                        positive = (mask&m).bit_count()
                        total[idx,2+a] += positive*(1-h)+(size-positive)*h
                        realized[idx,1+a] += size-positive if degrees[v]>=ks[v] else positive
    assert next(rows,None) is None
    assert realized.tolist()==counts
    assert np.all(total[:,2:]>=total[:,1,None]-1e-7)
    return total


def audit(root):
    total = integrate(root,arms,898,json.loads((root/'summary.json').read_text())['counts'])
    pooled = total.sum(0)
    ratio = pooled[1]/pooled[2+arms.index('small_fixed')]
    return dict(rates=rates,columns=['queries','bayes',*arms],expected=total.tolist(),
                pooled=pooled.tolist(),fraction=ratio,status='PASS' if ratio>=.9 else 'FAIL')


if __name__=='__main__':
    result = audit(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x') as f:
        print(json.dumps(result,indent=2),file=f)
