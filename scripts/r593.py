"""Force duplicate proposals for the queue, preserving all outputs."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.stats import t
from r592 import run,methods,factory,tape,prepare,collect,check

copies = [0,1,3]


def fixture(seed,j,k):
    edges,batches,changes = tape(seed,j,16,32)
    def item(v,h):
        return tuple(v) if h<=k else ('X',v[1],v[2])
    edges = [(u,*item(v,h)) for h in range(4) for u,*v in edges]
    current = prepare(edges)
    result = []
    for updates in changes:
        batch = []
        for u,i,v in updates:
            for h in range(4):
                slot = i+16*h
                value = item(v,h)
                if current[u][slot]==value:
                    assert h>k
                    value = ('X',v[1],(v[2]+1)%32)
                current[u][slot] = value
                batch.append((u,slot,value))
        result.append(batch)
    return edges,batches,result


def validate(seed,j,k,inputs):
    edges,_,changes = inputs
    graph = prepare(edges)
    assert len(graph)==32 and all(len(row)==64 for row in graph.values())
    for i,updates in enumerate(changes):
        if i:
            assert len(updates)==128 and len({u for u,_,_ in updates})==16
            assert len({(u,p//8) for u,p,_ in updates})==128
        for u,p,v in updates:
            graph[u][p] = v
        for row in graph.values():
            for h in range(1,4):
                part = row[h*16:(h+1)*16]
                if h<=k:
                    assert part==row[:16]
                else:
                    assert all(v[0]=='X' for v in part)
    if k:
        assert collect(inputs,'stock')[0]==collect(fixture(seed,j,0),'stock')[0]


def interaction(root):
    rows = list(map(json.loads,(root/'runs.jsonl').read_text().splitlines()))
    gains = {}
    for r in rows:
        gains[r['seed'],r['j'],r['copies']] = np.subtract(*[
            np.median([v[0] for v in r['times'][m]]) for m in methods])
    d = np.array([np.mean([gains[s,j,3]-gains[s,j,0] for j in range(2)]) for s in range(59301,59309)])
    rad = t.ppf(.975,7)*d.std(ddof=1)/np.sqrt(8)
    return dict(interval_ns=[d.mean()-rad,d.mean(),d.mean()+rad],
                status='PASS' if d.mean()-rad>0 else 'FAIL' if d.mean()+rad<=0 else 'UNCERTAIN')


if __name__=='__main__':
    root = Path(sys.argv[1])
    if sys.argv[2:]==['check']:
        check(root,593,'copies',copies,fixture,validate)
        counts = {}
        for line in (root/'queue.jsonl').read_text().splitlines():
            r = json.loads(line)
            key = r['seed'],r['j']
            assert counts.setdefault(key,r['early'])==r['early']
        assert interaction(root)==json.loads((root/'interaction.json').read_text())
    else:
        run(root,593,methods,['late'],'early',factory,fixture,copies,8,2,3,'copies')
        result = interaction(root)
        (root/'interaction.json').write_text(json.dumps(result,indent=2)+'\n')
        print(result)
