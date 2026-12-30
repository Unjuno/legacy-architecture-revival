"""Enumerate the complete query support independently of the BFS policy."""
import random
import numpy as np
from prefix_replay import m


def verify(task,log,pool,votes,rec):
    tied = pool[pool[:,0]==pool[0,0],1:].astype(int)
    n = len(tied)
    assert n==log['ties']
    slots = np.column_stack((tied[:,:10],(tied[:,10,None]>>np.arange(5))&1))
    counts = [list(col) for col in slots.T]
    i = max(range(n),key=lambda i:sum(col.count(x) for col,x in zip(counts,slots[i])))
    assert log['base']==tied[i].tolist()

    def exact(row):
        return int(m.equivalent((row[:10].tolist(),int(row[10])),task['gold']))

    base = exact(tied[i])
    rec.update(pair=n==2,base=base,target=base,random=base,expected=base)
    if n!=2:
        assert 'random' not in log and 'target' not in log
        return
    assert i==0
    flip = task['noise'][40]
    correct = np.array([base,exact(tied[1])])
    assert correct.sum()<=1
    words = np.flatnonzero(votes[0]!=votes[1])
    labels = np.array([m.accepts(*task['gold'],w)^flip for w in m.WORDS[:511]])
    winners = (votes[:2]!=labels).argmin(0)
    rec.update(eligible=bool(correct.sum()),flip=flip,separators=len(words),
               expected=float(correct[winners].mean()))
    for name,q in [('target',int(words[0])),('random',random.Random(task['key']+9000000).randrange(511))]:
        x = log[name]
        assert (x['q'],x['y'],x['index'])==(q,labels[q],winners[q])
        assert x['model']==tied[winners[q]].tolist()
        rec[name] = int(correct[winners[q]])
    assert rec['target']==int(rec['eligible'] and not flip)
    assert abs(rec['expected']-(base+(rec['target']-base)*len(words)/511))<1e-12
