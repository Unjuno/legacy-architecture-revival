"""Independent slot accounting on published fixed-arm timing matrices."""
from statistics import median
from unittest.mock import patch
import r815
from r814 import base,Path,sys,json,np,sizes,fixed
from r798 import truth


def read(study,name):
    return json.loads((base/study/name).read_text())


def timings(study,summaries):
    slots = {}
    for row in map(json.loads,(base/study/'runs.jsonl').read_text().splitlines()):
        seed,d,n,b,t,v = row['key']
        assert len(row['origins'])==n
        for k in sizes:
            key = (v,d,n,b,k)
            cell = slots.setdefault(key,{})
            assert (seed,t) not in cell
            cell[seed,t] = [median(row[str(k)][m])/1000 for m in fixed]
    assert len(slots)==64
    costs = {}
    for key,cell in slots.items():
        assert len(cell)==32
        values = np.array([cell[i] for i in sorted(cell)]).reshape(16,2,3)
        costs[key] = values.mean(1)
        assert np.allclose(values.mean((0,1)),list(summaries[study]['slots'][
            '_'.join(map(str,key))]['fixed_us'].values()),rtol=0,atol=1e-9)
    return costs


def audit():
    table = {(d,n,b,v):rows for d,n,b,v,rows in read('r815','policy.json')['entries']}
    r815.validate(table)
    calls = 0
    with patch.object(r815,'predict',side_effect=AssertionError) as generator:
        for (_,d,n,b,t,v),g,o,q in r815.stream():
            expected = truth(g,o,q)
            for i,k in enumerate(sizes):
                for j,m in enumerate(r815.builders):
                    assert r815.choose(m,g,o,q[:k],table)==table[d,n,b,v][j][i]
                    assert r815.execute(m,g,o,q[:k],table)==expected[:k]
                    calls += 1
        generator.assert_not_called()
    return calls,table


def analyze(table,summaries):
    prior,test = timings('r814',summaries),timings('r815',summaries)
    assert set(prior)==set(test)
    projected = []
    for key,y in test.items():
        v,d,n,b,k = key
        pooled = fixed.index(table[d,n,b,v][0][sizes.index(k)])
        transfer = prior[key].mean(0).argmin()
        best = y.mean(0).argmin()
        projected.append(y[:,[pooled,transfer,best]])
    per_seed = np.mean(projected,axis=0)
    pooled,transfer,best = per_seed.mean(0)
    assert np.isclose(best,summaries['r815']['hindsight_us'])
    assert np.isclose(pooled,summaries['r815']['projected_us']['pooled'])
    ix = np.random.default_rng(816).integers(16,size=(10000,16))
    draws = per_seed[ix].mean(1)
    lo,hi = np.quantile(draws[:,1]/draws[:,0],[.025,.975])
    return dict(status='PASS' if hi<=.95 else 'FAIL' if lo>.95 else 'UNCERTAIN',
                pooled_us=pooled,transfer_us=transfer,best_observed_us=best,
                ceiling_fraction=1-best/pooled,ratio=transfer/pooled,ci=[lo,hi])


if __name__=='__main__':
    summaries = {s:read(s,'summary.json') for s in ('r814','r815')}
    calls,table = audit()
    result = analyze(table,summaries)
    result.update(replay_calls=calls,generator_calls=0)
    with Path(sys.argv[1]).open('x') as f:
        print(json.dumps(result,indent=2),file=f)
