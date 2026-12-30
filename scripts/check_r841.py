"""Independent paired-world risk and equivariance checks."""
from scipy.stats import t
from r841 import arms,Path,sys,np,json,slots,product
from check_r839 import answer,target,pairs


def weight(x,prior):
    if prior=='fair':
        return 1/1024
    k = sum(x)
    return (4**k+4**(10-k))/(2*5**10)


def symmetry(x):
    z = (None,)+x[1:]
    f = slots(z,5)
    for p in [(1,0,2,3,4),(1,2,3,4,0)]:
        mapped = {tuple(sorted((p[i],p[j]))):v for (i,j),v in zip(pairs[:10],z)}
        g = slots(tuple(mapped[e] for e in pairs[:10]),5)
        assert f[0]==g[0] and all(f[i+1]==g[p[i]+1] for i in range(5))


def check(root):
    rows = iter(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    worlds = list(product((0,1),repeat=10))
    for x in worlds[:512]:
        symmetry(x)
    costs = {a:[] for a in arms}
    metrics = {a:[] for a in arms}
    for seed in range(84101,84106):
        saved = {}
        for x in worlds:
            r = next(rows)
            assert r['seed']==seed and r['x']==list(x)
            gold = target(x)
            ref = answer(gold)
            base = set(r['majority'][1])^ref
            for a in arms:
                b,h,c = r[a]
                assert b[1:10]==list(x[1:]) and h==sorted(answer(b))
                if a!='extra':
                    assert saved.setdefault((x[1:],a),b)==b
                else:
                    assert b==gold
                if a!='direct':
                    assert b==target(b[:10])
                if a=='partial':
                    assert b[0]==r['direct'][0][0]
                if a=='majority':
                    assert b[0]==int(sum(x[1:])>=5)
                if a=='zero':
                    assert b[0]==0
                err = set(h)^ref
                metrics[a].append([b==gold,1-len(err)/35,b[0]==x[0],
                                   len(base-err),len(err-base),35-len(base^err)])
                costs[a].append(c+[sum(c)])
    assert next(rows,None) is None
    out = dict(ns={a:np.percentile(v,[0,50,100],axis=0).tolist() for a,v in costs.items()})
    for prior in ('mixture','fair'):
        w = np.array([weight(x,prior) for x in worlds])
        assert np.isclose(w.sum(),1)
        cap = 1-sum(min(w[i],w[i+512])*len(answer(target(x))^answer(target(worlds[i+512])))/35
                    for i,x in enumerate(worlds[:512]))
        scores = {a:(np.array(v).reshape(5,1024,6)*w[None,:,None]).sum(1)
                  for a,v in metrics.items()}
        assert np.allclose(scores['majority'][:,1],cap)
        d = scores['direct'][:,1]-scores['majority'][:,1]
        radius = t.ppf(.975,4)*d.std(ddof=1)/np.sqrt(5)
        lo,hi = d.mean()-radius,d.mean()+radius
        out[prior] = dict(ceiling=cap,means={a:s.mean(0).tolist() for a,s in scores.items()},
                          delta=d.tolist(),interval=[lo,hi])
        if prior=='mixture':
            out['status'] = ('UNCERTAIN' if np.isclose(radius,0) else
                             'PASS' if lo>=.01 else 'FAIL' if hi<.01 else 'UNCERTAIN')
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = check(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
