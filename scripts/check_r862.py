"""Cluster-preserving conditional predictive replay of R860."""
from r858 import weights,permutations,np,json,Path,sys
from check_r856 import gzip,combinations


def audit(root):
    priors = [np.array(sorted(set(permutations(w)))) for w in weights]
    rng = np.random.default_rng(862)
    runs = np.zeros(20000,dtype=int)
    blocks = np.zeros((128,3))
    slots = 0
    timings = []
    path = root/'r860.jsonl'
    with (path.open() if path.exists() else gzip.open(str(path)+'.gz','rt')) as file:
        for r in map(json.loads,file):
            ns,diff,pred = r['trials'][0]['full']
            timings.append(ns)
            if not diff:
                continue
            f = r['f']
            prob = priors[f]
            options = np.array([[all(not b or (d>=k)==(b>0) for d,b in enumerate(row))
                                 for k in range(6)] for row in r['z']])
            likelihood = np.prod((options@prob.T).astype(float),axis=0)
            latent = rng.choice(len(prob),size=len(runs),p=likelihood/likelihood.sum())
            edges = {e for e,b in zip(combinations(range(12),2),r['x']) if b}
            by_type = {}
            for j,q in enumerate(r['q']):
                if diff>>j&1:
                    assert len(set(q))<3 and not any(e in edges for e in combinations(q,2))
                    by_type.setdefault(q[1],[]).append(j)
            for u,indices in by_type.items():
                slots += 1
                d = sum(u in e for e in edges)
                sign = sum(1 if pred[f]>>j&1 else -1 for j in indices)
                assert abs(sign)==len(indices)
                # Only the shared event cutoff <= degree is needed.
                conditional = prob*options[u]
                chance = conditional[:,:d].sum(1)/conditional.sum(1)
                runs += sign*np.where(rng.random(len(runs))<chance[latent],1,-1)
                actual = sign*(1 if r['ks'][u]<=d else -1)
                overlap = sum((r["control"]>>j)&1 for j in indices)
                blocks[r["seed"]-86001] += [actual,len(indices),overlap*(1 if actual>0 else -1)]
    actual,n,control = blocks.sum(0)
    summary = json.loads((root/'summary.json').read_text())['860']
    assert n==summary['totals'][2] and actual==summary['totals'][4]-summary['totals'][5]
    expected = summary['expected'][0]
    risk = runs/n
    se = risk.std(ddof=1)/np.sqrt(len(risk))
    assert abs(risk.mean()-expected)<=5*se
    lo,hi = np.percentile(risk,[2.5,97.5])
    draws = blocks[rng.integers(128,size=(10000,128))].sum(1)
    vals,counts = np.unique(runs,return_counts=True)
    return dict(slots=slots,actual=actual/n,expected=expected,simulated=risk.mean(),mcse=se,
                predictive=[lo,hi],status='PASS' if lo<=actual/n<=hi else 'FAIL',
                lower_tail=float(np.mean(runs<=actual)),ns=np.percentile(timings,[0,50,100]).tolist(),
                realized_ci=np.percentile(draws[:,0]/draws[:,1],[2.5,97.5]).tolist(),
                realized_contrast=[(actual-control)/n,*np.percentile(
                    (draws[:,0]-draws[:,2])/draws[:,1],[2.5,97.5])],
                histogram=[vals.tolist(),counts.tolist()])


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'predictive.json').open('x') as f:
        print(json.dumps(result),file=f)
