"""Regenerate all tasks. Verify skips and posterior actions independently."""
from r863 import Path,sys,json,inputs
from check_r860 import posterior,np,permutations,weights,combinations


def audit(root):
    priors = [np.array(sorted(set(permutations(w))))/40 for w in weights]
    data = np.zeros((512,2,7))
    with (root/'runs.jsonl').open() as file:
        for s in range(86301,86813):
            for f in range(2):
                for i,(ks,z,x,q) in enumerate(inputs(s,f)):
                    r = json.loads(next(file))
                    assert (r['seed'],r['f'],r['i'])==(s,f,i) and r['ns']>0
                    opts = [[k for k in range(6) if all(not v or (d>=k)==(v==1)
                             for d,v in enumerate(row))] for row in z]
                    active = {pair for pair,b in zip(combinations(range(12),2),x) if b}
                    deg = [sum(u in e for e in active) for u in range(12)]
                    terms = [(any(e in active for e in combinations(t,2)),
                              t[1] if len(set(t))<3 else None) for t in q]
                    tally = data[s-86301,f]
                    tally[0] += sum(u is not None for _,u in terms)
                    valid = any(not h and u is not None and min(opts[u])<deg[u]<=max(opts[u])
                                for h,u in terms)
                    if not valid:
                        assert r['answers'] is None and r['mask']==0
                        tally[1] += 1
                        continue
                    def hits(y):
                        return sum(1<<j for j,(h,u) in enumerate(terms)
                                   if h or (u is not None and deg[u]>=y[u]))
                    pairs = [posterior(opts,p) for p in priors]
                    masks = [hits(y) for y,_ in pairs]
                    diff = masks[0]^masks[1]
                    assert r['answers']==masks and diff==r['mask']
                    if diff:
                        gold = hits(ks)
                        fixes = (diff&(masks[1-f]^gold)).bit_count()
                        expected = sum(abs(2*pairs[f][1][u,:deg[u]].sum()-1)
                                       for j,(_,u) in enumerate(terms) if diff>>j&1)
                        tally[2:] += [1,diff.bit_count(),fixes,diff.bit_count()-fixes,expected]
        assert next(file,None) is None
    totals = data.sum((0,1))
    b = data.sum(1)[np.random.default_rng(863).integers(512,size=(10000,512))].sum(1)
    assert b[:,3].min()>0
    lo,hi = np.percentile((b[:,4]-b[:,5])/b[:,3],[2.5,97.5])
    return dict(counts=totals.tolist(),families=data.sum(0).tolist(),expected=totals[6]/totals[3],
                realized=[(totals[4]-totals[5])/totals[3],lo,hi],
                status='PASS' if lo>0 else 'FAIL' if hi<=0 else 'UNCERTAIN')


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = audit(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
