"""Replay all revisions, including independent graph edits and membership."""
from r838 import Path,sys,json,stream,arms,stage,replace,Snapshot,table
from check_r835 import np,expected,immutable_columns


def verify(row):
    g,o,q,batches = stream(row['seed'],row['i'])
    ref = {u:list(edges) for u,edges in g.items()}
    plan = Snapshot(g,table)
    truth = [expected(ref,o,q)]
    j = q.index((386,'Reference Resolution'))
    assert len({(u,k) for b in batches for u,k,_ in b if u!=384})==496
    for edits in batches:
        assert len(edits)==32
        for u,k,edge in edits:
            ref[u][k] = edge
        h,d = stage(g,edits)
        assert replace(g,edits)==ref==h
        child = plan.patch(d)
        assert plan.run(o,q)==truth[-1]
        assert child._channels==immutable_columns(ref,'hybrid')[0]
        truth.append(expected(ref,o,q))
        assert truth[-1][j]!=truth[-2][j] and child.run(o,q)==truth[-1]
        plan,g = child,h
    assert row['answers']==dict.fromkeys(arms,truth)
    assert len(row['ns'])==5
    for trial in row['ns']:
        assert set(trial)==set(arms)
        for times in trial.values():
            assert len(times)==18 and all(a<b for a,b in zip([0]+times,times))


def analyze(rows):
    keys = [(s,i) for s in range(83801,83817) for i in range(3)]
    for r,key in zip(rows,keys,strict=True):
        assert key==(r['seed'],r['i'])
        verify(r)
    ids = np.random.default_rng(838).integers(16,size=(10000,16))
    samples = {a:np.array([[t[a] for t in r['ns']] for r in rows]) for a in arms}
    out = dict(numpy=np.__version__,prefixes=[])
    for k in range(18):
        x = {a:np.median(v[:,:,k],axis=1).reshape(16,3) for a,v in samples.items()}
        avg = {a:v.mean() for a,v in x.items()}
        boot = {a:v.mean(1)[ids].mean(1) for a,v in x.items()}
        rec = dict(mean_ns=avg,raw_ns={a:np.percentile(v[:,:,k],[0,50,100]).tolist()
                                     for a,v in samples.items()})
        for a in ('full','lazy'):
            rec[a] = [avg[a]/avg['cow'],*np.percentile(boot[a]/boot['cow'],[1.25,98.75])]
        out['prefixes'].append(rec)
    primary = [out['prefixes'][8][a] for a in ('full','lazy')]
    out['status'] = ('PASS' if min(x[1] for x in primary)>=2 else
                     'FAIL' if min(x[2] for x in primary)<2 else 'UNCERTAIN')
    return out


if __name__=='__main__':
    root = Path(sys.argv[1])
    result = analyze(list(map(json.loads,(root/'runs.jsonl').read_text().splitlines())))
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
