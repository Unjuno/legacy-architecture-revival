"""Post hoc Decimal check of all new Q violations and closest threshold cases."""
from decimal import Decimal as D, localcontext
import json
from pathlib import Path
import sys
import numpy as np


def verify(t,policy,continuous=False):
    s,l,p = ((D.from_float(float(x))/100 if continuous else D(int(x))/200) for x in t)
    optimum = [[D(0)]*3 for _ in range(81)]
    actual = [[D(0)]*3 for _ in range(81)]
    for n in reversed(range(80)):
        z,one = D(1),D(0)
        for k in range(1,81-n):
            rate = s if n+k<=64 else l
            z,one = z*(1-rate),one*(1-rate)+z*rate
            for e in range(int(n==79),min(1,n)+1):
                cost = k+10*p+z*optimum[n+k][e]+one*optimum[n+k][e+1]
                if k==1 or cost<optimum[n][e]:
                    optimum[n][e] = cost
                if k==policy[min(157,max(0,2*n-1+e))]:
                    actual[n][e] = k+10*p+z*actual[n+k][e]+one*actual[n+k][e+1]
    return actual[0][0]/optimum[0][0]-1


def audit(root):
    with np.load(root/'audit.npz') as f:
        half,block,policy,keys = (f[k] for k in ('half','block','policy','keys'))
        gap = f['approx']/f['optimum']-1
    candidates = np.flatnonzero((block!=0)&(half[:,0]>6))
    close = candidates[np.argsort(abs(gap[candidates]-.01))[:20]]
    rows = []
    with localcontext() as ctx:
        ctx.prec = 45
        for i in np.union1d(close,candidates[gap[candidates]>.01]):
            s,l,p = map(int,half[i])
            late = 18 if l<=34 else 52
            assert tuple(half[keys[i]])==(s,late+2*(s==late),p)
            v = verify(half[i],policy[keys[i]])
            assert abs(float(v)-gap[i])<1e-12
            assert (v>D('0.01'))==bool(gap[i]>.01)
            rows.append(dict(index=int(i),spec=(half[i]/2).tolist(),relative=str(v)))
    return rows


if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1])),indent=2))
