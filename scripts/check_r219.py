"""Brute-force all 130305 pairs and integrate the four noise patterns."""
from itertools import product
import numpy as np
from prefix_replay import m


def audit(task,log,rec,tables,v,q,fixed):
    i,j = np.triu_indices(511,1)
    codes = 2*v[:,i]+v[:,j]
    sizes = 1+(np.diff(np.sort(codes,axis=0),axis=0)>0).sum(0)
    best = sizes.argmax()
    words = [int(i[best]),int(j[best])]
    assert words==log['joint']['words']
    cap = int(sizes[best])
    assert cap==log['joint']['capacity']
    rec['capacity'] = cap
    rec['balanced'] = len({tuple(col^col[0]) for col in v.T if col.sum()==2})

    def second(y):
        branch = v[v[:,q]==y]
        ones = branch.sum(0)
        score = np.minimum(ones,len(branch)-ones)
        return int(score.argmax()) if score.max() else fixed

    rec['adaptive_capacity'] = len({(row[q],row[second(row[q])]) for row in v})
    assert rec['adaptive_capacity']-cap==int(rec['balanced']==1)
    labels = [m.accepts(*task['gold'],w) for w in m.WORDS[:511]]
    for name in ('joint','adaptive','fixed'):
        expected = 0
        for a,b in product(range(2),repeat=2):
            first = words[0] if name=='joint' else q
            y = labels[first]^a
            last = words[1] if name=='joint' else second(y) if name=='adaptive' else fixed
            z = labels[last]^b
            loss = (v[:,first]!=y).astype(int)+(v[:,last]!=z)
            table = tables[loss.argmin()]
            exact = int(m.equivalent((table[:10],table[10]),task['gold']))
            expected += exact*(.05 if a else .95)*(.05 if b else .95)
            if [a,b]==task['noise'][40:]:
                assert table==log[name]['model']
                if name=='joint':
                    assert [y,z]==log[name]['labels']
                    rec[name] = exact
                assert rec[name]==exact
        rec[name+'_expected'] = expected
