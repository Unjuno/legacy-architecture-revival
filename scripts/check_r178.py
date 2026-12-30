"""Independent full trace and selection replay, exhaustive spot checks."""
import json, random, sys
from pathlib import Path
import numpy as np
from dfa_five import m, catalogue, verify_optimum, agreement, loss

root = Path(sys.argv[1])
rows = list(map(json.loads,(root/'tasks.jsonl').open()))
decisions = list(map(json.loads,(root/'decisions.jsonl').open()))
lines = (root/'search.txt').read_text().splitlines()
assert len(rows)==len(decisions)==len(lines)-1==384
seen = {tuple(r['gold'][0]) for p in Path('results/r176').glob('1760?.jsonl')
        for r in map(json.loads,p.open()) if r['target'] is None}
panel = json.load(open('results/r152/panels.json'))['panel']
t,valid = catalogue()
lookup = {tuple(row):i for i,row in enumerate(t)}
g,n,setup,hz = map(int,lines[0].split())
assert (g,n)==(len(t),valid.sum())
report = dict(setup_s=setup/hz)
bounds = []
arms = ['base','repeat','uniform','active']
with (root/'scores.jsonl').open('x') as fh:
    for block,seed in enumerate(range(17801,17804)):
        scores = []
        for i in range(128):
            pos = 128*block+i
            r,d = rows[pos],decisions[pos]
            key = seed*1000+i
            assert key==r['key']
            gt = r['gold']
            assert tuple(gt[0]) not in seen and valid[lookup[tuple(gt[0])],gt[1]-1]
            seen.add(tuple(gt[0]))
            qs = panel+random.Random(key+1000000).sample([q for q in range(511) if q not in panel],32)
            rng = random.Random(key)
            noise = [int(rng.random()<.05) for _ in range(56)]
            assert qs[48:]==r['extra'] and noise[48:]==r['noise']
            assert r['trace']==[[q,m.accepts(*gt,m.WORDS[q])^z] for q,z in zip(qs[:48],noise)]
            ticks,*raw = map(int,lines[pos+1].split())
            candidates = [(e[0],e[1:11],e[11]) for e in np.reshape(raw,(64,12)).tolist()]
            assert candidates==sorted(candidates)
            if i==0:
                assert candidates==verify_optimum(r['trace'],t,valid,64)
            machines = [(u,a) for s,u,a in candidates]
            assert len({(tuple(u),a) for u,a in machines})==64
            for s,u,a in candidates:
                assert 1<=a<=30 and valid[lookup[tuple(u)],a-1] and s==loss((u,a),r['trace'])
            rec = dict(key=key,included=tuple(gt) in machines,search_ms=ticks*1000/hz)
            for arm in arms:
                errors = [s for s,u,a in candidates]
                if arm!='base':
                    assert len(d[arm]['trace'])==8 and d[arm]['ns']>0
                    for j,(q,y) in enumerate(d[arm]['trace']):
                        if arm=='active':
                            top = sorted(range(64),key=errors.__getitem__)[:16]
                            v = np.array([[m.accepts(*machines[k],w) for w in m.WORDS] for k in top])
                            count = v.sum(0)
                            assert q==np.argmax(np.where(v[0]!=v[1],count*(16-count),-1))
                        else:
                            assert q==qs[j if arm=='repeat' else 48+j]
                        assert y==m.accepts(*gt,m.WORDS[q])^noise[48+j]
                        errors = [s+(m.accepts(*x,m.WORDS[q])!=y) for s,x in zip(errors,machines)]
                    assert d[arm]['selected']==errors.index(min(errors))
                winner = machines[errors.index(min(errors))]
                correct = m.equivalent(winner,gt)
                assert correct==(winner==tuple(gt))
                rec[arm] = [int(correct),agreement(winner,gt),0 if arm=='base' else d[arm]['ns']/1e6]
            print(json.dumps(rec),file=fh)
            scores.append(rec)
        b = report[seed] = dict(included=sum(s['included'] for s in scores),
                search_ms=np.quantile([s['search_ms'] for s in scores],[0,.5,1]).tolist())
        for arm in arms:
            exact,acc,ms = np.array([s[arm] for s in scores]).T
            b[arm] = dict(exact=int(exact.sum()),accuracy=acc.mean(),ms=np.quantile(ms,[0,.5,1]).tolist())
        delta = np.array([s['active'][0]-s['uniform'][0] for s in scores])
        ci = np.quantile(np.random.default_rng(seed).choice(delta,(10000,128)).mean(1),[.025,.975])
        b.update(delta=delta.mean(),ci=ci.tolist(),wins=int(sum(delta>0)),losses=int(sum(delta<0)))
        bounds.append(ci)
report['decision'] = ('PASS' if all(l>=.05 for l,h in bounds) else
                      'FAIL' if all(h<.05 for l,h in bounds) else 'UNCERTAIN')
print(json.dumps(report,indent=2))
