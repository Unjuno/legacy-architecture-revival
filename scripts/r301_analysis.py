"""Check earliest valid prefixes against reconstructed scalar loss vectors."""
import json
from pathlib import Path
import sys
import random
import numpy as np

root = Path(sys.argv[1])
timings,counts,initial = [],[],[]
mismatch = 0
with open('results/r300/tasks.jsonl') as src,(root/'tasks.jsonl').open() as dst:
    for i,(r,x) in enumerate(zip(map(json.loads,src),map(json.loads,dst),strict=True)):
        assert r['key']==x['key']==(30001+i//128)*1000+i%128
        seq = random.Random(r['key']).sample('FST',3)
        assert [s['mode'] for s in x['samples']]==sum([seq[j:]+seq[:j] for j in range(3)],[])
        raw = bytes.fromhex(r['body'])
        pool = [raw[k:k+11] for k in range(0,len(raw),11)]
        loss = [int(k>=r['n']) for k in range(len(pool))]
        stops = {'F':8}
        for j,s in enumerate(r['steps']):
            idx = loss.index(min(loss))
            rivals = [(v,k) for k,v in enumerate(loss) if k!=idx]
            assert pool[idx].hex()==s['direct']
            second = min(rivals,default=(10000,0))
            assert (second[0]-loss[idx] if rivals else None)==s['gap']
            if second[0]>loss[idx]+8-j:
                stops.setdefault('S',j)
            if second>(loss[idx]+8-j,idx):
                stops.setdefault('T',j)
            if j<8:
                for k,t in enumerate(pool):
                    h = 0
                    for bit in bin(s['q']+1)[3:]:
                        h = t[2*h+int(bit)]
                    loss[k] += ((t[10]>>h)&1)!=s['y']
        assert stops.get('T',8)<=stops.get('S',8)
        for s in x['samples']:
            n = stops.get(s['mode'],8)
            assert s['extra']==[[v['q'],v['y']] for v in r['steps'][:n]]
            assert s['table']==r['steps'][n]['direct']
            mismatch += s['table']!=r['steps'][8]['direct']
        counts.append([40+stops.get(a,8) for a in 'FST'])
        for field,store in [('elapsed',timings),('initial',initial)]:
            store.append([np.mean([s[field] for s in x['samples'] if s['mode']==a])/1e6 for a in 'FST'])
assert len(counts)==384
t,c = np.array(timings),np.array(counts)
report = dict(mismatches=mismatch,blocks=[],arms={})
for i,a in enumerate('FST'):
    report['arms'][a] = dict(answers=c[:,i].mean(),early=int(sum(c[:,i]<48)),
        elapsed_ms=[t[:,i].mean(),*np.quantile(t[:,i],[0,.5,1])],
        initial_ms=np.mean(initial,0)[i],delayed_ms=(t[:,i]+c[:,i]).mean())
for i in range(3):
    seed = 30001+i
    ix = np.random.default_rng(seed).integers(128,size=(10000,128))+128*i
    ix = np.vstack((np.arange(128)+128*i,ix))
    metrics = dict(H02=48-c[ix,2].mean(1),H09=t[ix,2].mean(1)/t[ix,0].mean(1))
    report['blocks'].append(dict(seed=seed,**{k:[v[0],*np.quantile(v[1:],[.005,.995])]
                                              for k,v in metrics.items()}))
for k,cut in [('H02',1),('H09',.95)]:
    bounds = np.array([b[k][1:] for b in report['blocks']])
    if k=='H09':
        bounds,cut = -bounds[:,::-1],-cut
    lo,hi = bounds.T
    report[k] = ('UNCERTAIN' if any(lo==hi) else 'PASS' if all(lo>=cut)
                 else 'FAIL' if all(hi<cut) else 'UNCERTAIN')
if mismatch:
    report['H09'] = 'FAIL'
print(json.dumps(report,indent=2))
