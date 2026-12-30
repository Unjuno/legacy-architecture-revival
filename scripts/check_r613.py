"""Check exact edge multiplicity, scan work and every R613 answer."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
from check_r612 import oracle
from r607 import Sets
from r613 import arms, regimes, seeds, cuts, hub_cuts, grouped, intervention, streams, load_db, sequence


def verify(graph,schedule):
    assert len({u for changes in schedule for u,_,_ in changes})==1024
    current = graph.copy()
    engine = Sets({},current)
    apply = intervention(schedule,True,grouped)
    work = []
    for j,changes in enumerate(schedule):
        # Independent list replay, including append order after restoration.
        active = {ps[i] for u,ps,i in changes}
        lists = {p:engine.children[p].copy() for p in active}
        for u,ps,i in schedule[j-1] if j else []:
            if ps[i] in active:
                lists[ps[i]].append(u)
        probes = 0
        scans = sum(map(len,lists.values()))
        for u,ps,i in changes:
            bucket = lists[ps[i]]
            k = bucket.index(u)
            probes += k+1
            bucket.pop(k)
        apply(j,engine,current)
        assert all(engine.children[p]==v for p,v in lists.items())
        expected = Counter((u,p) for u,parents in graph.items() for p in parents)
        for u,ps,i in changes:
            expected[u,ps[i]] -= 1
        assert Counter((u,p) for u,ps in current.items() for p in ps)==expected
        assert Counter((u,p) for p,us in engine.children.items() for u in us)==expected
        work.append([len(active),probes,scans])
    assert current==graph
    return work


def audit(root,archive):
    toy = {'x':['a','b','a']}
    grouped(toy,[('a',('x',),0)])
    assert toy['x']==['b','a']
    lemmas,graph,_ = load_db(archive)
    keys = sorted(lemmas)
    degree = Counter(p for parents in graph.values() for p in parents)
    top = sorted(degree,key=lambda p:(-degree[p],p))[:10]
    targets = sorted({w for v in sequence for w in v})
    tables = {}
    for v in sequence:
        positions = [targets.index(w) for w in v]
        tables[tuple(v)] = bytes(sum(16>>i for i,k in enumerate(positions) if flag&(1<<k))
                                 for flag in range(1<<len(targets)))
    original = oracle(lemmas,graph,[])
    with gzip.open(root/'runs.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    details = []
    for seed,row in zip(seeds,rows,strict=True):
        assert row['seed']==seed
        inputs = streams(keys,seed)
        for regime,make in zip(regimes,[cuts,hub_cuts]):
            schedule = make(graph,seed)
            if regime=='hub':
                assert all(ps[i] in top for changes in schedule for u,ps,i in changes)
            work = verify(graph,schedule)
            for j,(batch,output,changes) in enumerate(zip(inputs,row[regime]['output'],schedule,strict=True)):
                current = oracle(lemmas,graph,changes) if changes else original
                errors = []
                for (v,words),encoded in zip(batch,output,strict=True):
                    table = tables[v]
                    expected = bytes(table[current[w]] for w in words)
                    assert len(words)==4096 and expected.hex()==encoded
                    stale = bytes(table[original[w]] for w in words)
                    errors.append(sum(a!=b for a,b in zip(expected,stale)))
                assert changes or not sum(errors)
                details.append(dict(seed=seed,regime=regime,stream=j,work=work[j],wrong=errors))
    result = dict(degrees=[degree[p] for p in top])
    for regime in regimes:
        subset = [r for r in details if r['regime']==regime and r['stream'] in (1,2)]
        stats = result[regime] = dict(work=np.mean([r['work'] for r in subset],0).tolist(),
                                      stale=sum(sum(r['wrong']) for r in subset))
        print(regime,stats)
        totals,edits = {},{}
        for arm in arms:
            records = [r[regime][arm] for r in rows]
            times = np.array([r['times'] for r in records])/1e6
            setup = np.array([r['setup'] for r in records])/1e6
            edit = np.array([r['edit_ns'] for r in records])/1e6
            assert times.shape==(8,4,3) and edit.shape==(8,4,2)
            assert times.min()>0 and edit.min()>=0 and (times[:,:,1]>times[:,:,0]+edit.sum(2)).all()
            total = totals[arm] = setup[:,0]+times[:,:,1].sum(1)
            edits[arm] = edit[:,:,1].sum(1)
            stats[arm] = dict(total_ms=total.mean(),cpu_ms=(setup[:,1]+times[:,:,2].sum(1)).mean(),
                              range_ms=np.quantile(total,[0,.5,1]).tolist(),edit_ms=edit.sum(1).mean(0).tolist(),
                              peak_kib=np.median([r['kib'][-1][-1] for r in records]))
            print(arm,total.mean(),edits[arm].mean())
        for key,x,y,goal in [('total',totals['list'],totals['rebuild'],.1),
                             ('maintenance',edits['group'],edits['list'],.25)]:
            delta = 1-x/y
            rad = t.ppf(.9875,7)*delta.std(ddof=1)/np.sqrt(8)
            lo,hi = delta.mean()-rad,delta.mean()+rad
            stats[key] = dict(ci=[lo,delta.mean(),hi])
            if regime=='hub':
                stats[key]['status'] = 'PASS' if lo>=goal else 'FAIL' if hi<goal else 'UNCERTAIN'
            print(key,stats[key])
    for name,data in [('report',result),('checks',details)]:
        path = root/(name+'.json')
        if path.exists():
            assert json.loads(path.read_text())==data
        else:
            path.write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
