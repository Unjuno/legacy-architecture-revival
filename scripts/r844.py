"""Backward minimization. A last read is needed iff two outputs differ."""
from r843 import compile_policy,worlds

groups = [[tuple(i for i,w in enumerate(worlds) if w[r]==b) for b in (0,1)]
          for r in range(3)]


def backward(v,w):
    best = None
    for r,(left,right) in enumerate(groups):
        a,b = [j for j in range(3) if j!=r]
        cost = 0
        policy = [r]
        for i,j,k,l in (left,right):
            if v[i]==v[j]==v[k]==v[l]:
                policy.append(a)
                continue
            cost += w[i]+w[j]+w[k]+w[l]
            first = (w[i]+w[j])*(v[i]!=v[j])+(w[k]+w[l])*(v[k]!=v[l])
            second = (w[i]+w[k])*(v[i]!=v[k])+(w[j]+w[l])*(v[j]!=v[l])
            policy.append(a if first<=second else b)
            cost += min(first,second)
        if best is None or cost<best[0]:
            best = cost,tuple(policy)
    return best[1]


if __name__=='__main__':
    from r843 import run,Path,sys
    run(Path(sys.argv[1]),backward)
