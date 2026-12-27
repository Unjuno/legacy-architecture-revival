"""Verify ranking and enumerate all random query outcomes."""
import random
import numpy as np
from prefix_replay import m


def verify(task,log,pool,votes,rec):
    tied = pool[pool[:,0]==pool[0,0],1:].astype(int)
    n = len(tied)
    assert n==log['ties']
    slots = np.column_stack((tied[:,:10],(tied[:,10,None]>>np.arange(5))&1))
    counts = [list(col) for col in slots.T]
    rank = sorted(range(n),key=lambda i:-sum(col.count(x) for col,x in zip(counts,slots[i])))
    tables = tied[rank].tolist()
    assert tables[0]==log['base']
    target = task['gold'][0]+[task['gold'][1]]
    base = int(tables[0]==target)
    assert base==m.equivalent((tables[0][:10],tables[0][10]),task['gold'])
    rec.update(ties=n,base=base,eligible=target in tables)
    if n==1:
        assert 'target' not in log and 'random' not in log
        return
    v = votes[rank].astype(int)
    q = int(abs(2*v.sum(0)-n).argmin())
    labels = np.array([m.accepts(*task['gold'],w)^task['noise'][40] for w in m.WORDS[:511]])
    winners = (v==labels).argmax(0)
    rec['expected'] = float((winners==tables.index(target)).mean()) if target in tables else 0.
    options = [tables[int((v[:,q]==y).argmax())] for y in (0,1)]
    assert options[0]!=options[1]
    rec['reachable'] = target in options
    for name,word in [('target',q),('random',random.Random(task['key']+9000000).randrange(511))]:
        arm = log[name]
        assert (arm['q'],arm['y'])==(word,labels[word])
        table = tables[winners[word]]
        assert arm['model']==table
        rec[name] = int(m.equivalent((table[:10],table[10]),task['gold']))
        assert rec[name]==int(table==target)
    assert rec['target']==int(rec['reachable'] and not task['noise'][40])
    if task['key']//100000 in (218,219) and n>=3:
        # Maximizing minority counts minimizes absolute imbalances.
        margins = [abs((2*v[v[:,q]==bit]-1).sum(0)) for bit in (0,1)]
        fixed = int((margins[0]+margins[1]).argmin())
        y = labels[q]
        adaptive = int(margins[y].argmin()) if (v[:,q]==y).sum()>1 else fixed
        if n==3:
            assert fixed==adaptive
        rec['changed_query'] = fixed!=adaptive
        for name,word in [('fixed',fixed),('adaptive',adaptive)]:
            z = m.accepts(*task['gold'],m.WORDS[word])^task['noise'][41]
            assert (word,z)==(log[name]['q'],log[name]['y'])
            winner = max(range(n),key=lambda i:int(v[i,q]==y)+int(v[i,word]==z))
            table = tables[winner]
            assert table==log[name]['model']
            rec[name] = int(m.equivalent((table[:10],table[10]),task['gold']))
            assert rec[name]==int(table==target)
        rec['changed_output'] = log['fixed']['model']!=log['adaptive']['model']
        if task['key']//100000==219:
            from check_r219 import audit
            audit(task,log,rec,tables,v,q,fixed)
