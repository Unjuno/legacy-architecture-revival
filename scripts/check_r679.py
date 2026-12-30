"""Independent shortlist evaluation. Integrate unseen error by union size."""
from functools import lru_cache
import json
from pathlib import Path
from statistics import median
import sys
import numpy as np
from r665 import save
from r677 import tasks


@lru_cache(None)
def mistakes(d,shared):
    # Rename the relevant slots to two five-bit blocks overlapping in 'shared'.
    a,b = 31,31<<(5-shared)
    return sum(((x&a).bit_count()>=3)!=((x&b).bit_count()>=3) for x in range(1<<d))


def audit(root):
    prior = json.loads(Path('results/r678/report.json').read_text())
    result = {}
    for d in (10,12,14,16):
        metrics,delta,speed,quality = {},[],[],[]
        for i in range(3):
            seed = 67701+i
            data = json.loads((root/f'{seed}.json').read_text())
            run = data['runs'][str(d)]
            diff = []
            for j,((target,ids,y),row) in enumerate(zip(tasks(d,seed),run['rows'],strict=True)):
                m,base,n = prior[str(d)]['passive'][128*i+j]
                assert m==target and row['factored']['pick']==base
                def errors(p):
                    return sum(((x&p).bit_count()>=3)!=v for x,v in zip(ids,y))
                for name,arm in row.items():
                    pool = arm['pool'] if name!='factored' else [base]
                    assert len(set(pool))==len(pool)==(1 if name=='factored' else 16)
                    assert all(type(v)==int and 0<v<1<<d and v.bit_count()==5 for v in pool)
                    losses = list(map(errors,pool))
                    assert arm['pick']==pool[losses.index(min(losses))]
                    for k in ([1] if name=='factored' else [1,4,16]):
                        p = pool[losses.index(min(losses[:k]))]
                        wrong = mistakes(d,(p&m).bit_count())-errors(p)
                        key = name if name=='factored' else name+str(k)
                        a = metrics.setdefault(key,dict(hits=0,exact=0,consistent=0,
                                                        ambiguous_misses=0,unseen_errors=0))
                        a['hits'] += int(target in pool[:k])
                        a['exact'] += int(p==m)
                        a['consistent'] += int(not errors(p))
                        a['ambiguous_misses'] += int(n>1 and p!=m)
                        a['unseen_errors'] += wrong
                diff.append(int(row['learned']['pick']==m)-int(row['hand']['pick']==m))
            delta.append(diff)
            med = {k:median(r[k]['ns'] for r in run['rows']) for k in row}
            speed.append((med['factored']+run['setup']/100)/(med['learned']+sum(data['offline'])/100))
            quality.append(sum(int(r['learned']['pick']==m)-int(r['factored']['pick']==m)
                               for r,(m,_,_) in zip(run['rows'],tasks(d,seed)))/128)
        for a in metrics.values():
            a['accuracy'] = 1-a['unseen_errors']/(384*((1<<d)-32))
        result[str(d)] = dict(metrics=metrics,speed=speed,quality=quality)
        print(d,[(k,v['exact']) for k,v in metrics.items()])
    draw = np.random.default_rng(67904).integers(128,size=(10000,3,128))
    lo,hi = np.percentile(np.array(delta)[np.arange(3)[:,None],draw].mean((1,2)),[2.5,97.5])
    h08 = 'UNCERTAIN' if lo==hi else 'PASS' if lo>=.02 else 'FAIL' if hi<.02 else 'UNCERTAIN'
    h09 = 'PASS' if min(speed)>=2 and min(quality)>=-.01 else (
        'FAIL' if max(speed)<2 or max(quality)<-.01 else 'UNCERTAIN')
    result['primary'] = dict(interval=[lo,hi],delta=np.mean(delta),H08=h08,H09=h09,
                             gains=int((np.array(delta)>0).sum()),losses=int((np.array(delta)<0).sum()))
    print(result['primary'],speed,quality)
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    save(root/'report.json',audit(root))
