"""Independent scalar greedy decoder and pairwise agreement scoring."""
import numpy as np
from prefix_replay import m, valid, target_index
from dfa_five import agreement


def verify(task,log,pool,rec,root):
    import json
    import math
    seed = 18100+(task['key']//1000)%100
    assert log['fit']==seed
    with np.load(f'results/r181/{seed}.npz') as data:
        w,v,b,c = [data[f'arr_{i}'].astype(float) for i in range(4)]
    z = np.maximum(0,b+sum((2*y-1)*w[q] for q,y in task['trace']))@v+c
    greedy = []
    for j in range(10):
        count = max(greedy,default=0)+1
        legal = [k for k in range(min(5,count+1))
                 if max(count,k+1)>=min(5,(j+1)//2+1) and max(count,k+1)+9-j>=5]
        greedy.append(max(legal,key=lambda k:z[5*j+k]))
    greedy.append(sum(1<<i for i in range(5) if z[50+i]>=0))
    tied = pool[pool[:,0]==pool[0,0],1:].astype(int)
    assert len(tied)==log['ties']
    target = task['gold'][0]+[task['gold'][1]]
    rec['eligible'] = bool((tied==target).all(1).any())
    rec['ties'] = len(tied)
    slots = np.array([list(row[:10])+[(row[10]>>i)&1 for i in range(5)] for row in tied])
    expected = dict(direct=greedy,catalogue=tied[0].tolist())
    counts = [list(col) for col in slots.T]
    idx = max(range(len(slots)),key=lambda i:sum(col.count(x) for col,x in zip(counts,slots[i])))
    expected['consensus'] = tied[idx].tolist()
    for name,values in [('assisted',z),('zero',np.maximum(0,b)@v+c)]:
        scores = [sum(values[5*i+k] for i,k in enumerate(row[:10]))+sum(
            values[50+i] for i in range(5) if row[10+i]) for row in slots]
        expected[name] = tied[np.argmax(scores)].tolist()
    if task['key']//100000==213:
        raw = json.loads((root/'fit.json').read_text())['counts']
        for name in ('empirical','categorical'):
            values = [math.log(n+1)-(0 if i<50 and name=='categorical' else math.log(16385-n))
                      for i,n in enumerate(raw)]
            scores = [sum(values[5*i+k] for i,k in enumerate(row[:10]))+sum(
                values[50+i] for i in range(5) if row[10+i]) for row in slots]
            expected[name] = tied[np.argmax(scores)].tolist()
    if task['key']//100000==214:
        import random
        rng = random.Random(task['key']+7000000)
        for name,length in [('short',8),('long',68)]:
            words = range(256) if length==8 else [rng.getrandbits(68) for _ in range(256)]
            states = np.zeros((len(tied),256),np.int32)
            for j in reversed(range(length)):
                bits = np.array([(word>>j)&1 for word in words])
                states = tied[np.arange(len(tied))[:,None],states*2+bits]
            votes = ((tied[:,10,None]>>states)&1)*2-1
            scores = (votes@votes.sum(0)+256*len(tied))//2
            assert scores.tolist()==log[name]['scores']
            expected[name] = tied[np.argmax(scores)].tolist()
    for name,table in expected.items():
        assert table==log[name]['model']
        t,a = table[:10],table[10]
        index = target_index[tuple(t)]
        minimal = bool(0<a<31 and valid[index,a-1])
        exact = int(m.equivalent((t,a),task['gold']))
        assert exact==int(table==target)
        rec[name] = dict(exact=exact,minimal=minimal,agreement=agreement((t,a),task['gold']))
