import numpy as np
from r440 import score


def route(lines,grid):
    ids = np.zeros(len(grid),int)
    for i,line in enumerate(lines[1:]):
        col,left,right,cut = line.split()[:4]
        if int(col)>=0:
            ix = np.flatnonzero(ids==i)
            ids[ix] = np.where(grid[ix,int(col)]<=float(cut),int(left),int(right))
    return ids


def select(lines,z,y,evaluate=score):
    leaves = route(lines,z)
    trees = {a:lines.copy() for a in 'ATU'}
    cases,policies,groups = [],[],[]
    for leaf in np.unique(leaves):
        ix = np.flatnonzero(leaves==leaf)
        mean = np.rint(y[ix].mean(axis=0)).astype('u1')
        old = np.array(lines[leaf+1].split()[4:],int)
        assert np.array_equal(old,mean) and len(ix)>=2
        candidates = np.vstack((mean,y[ix]))
        groups.append((leaf,ix,candidates))
        cases.append(np.tile(z[ix],(len(candidates),1)))
        policies.append(np.repeat(candidates,len(ix),axis=0))
    losses = evaluate(np.vstack(cases),np.vstack(policies))
    if evaluate is not score:
        ambiguous = []
        offset = 0
        for leaf,ix,candidates in groups:
            end = offset+len(ix)*len(candidates)
            values = losses[offset:end].reshape(len(candidates),len(ix)).mean(axis=1)
            for start in (0,1):
                v = values[start:]
                tied = candidates[start:][v-v.min()<1e-10]
                if np.any(tied!=tied[0]):
                    ambiguous.append(np.arange(offset,end))
                    break
            offset = end
        if ambiguous:
            ids = np.concatenate(ambiguous)
            losses[ids] = score(np.vstack(cases)[ids],np.vstack(policies)[ids])
    offset = 0
    audit = []
    for leaf,ix,candidates in groups:
        end = offset+len(ix)*len(candidates)
        values = losses[offset:end].reshape(len(candidates),len(ix)).mean(axis=1)
        offset = end
        choices = [0,1+int(values[1:].argmin()),int(values.argmin())]
        prefix = lines[leaf+1].split()[:4]
        for a,k in zip('ATU',choices):
            trees[a][leaf+1] = ' '.join(prefix+list(map(str,candidates[k])))
        audit.append([int(leaf),ix.tolist(),values.tolist(),choices])
    assert offset==len(losses) and trees['A']==lines
    return trees,audit
