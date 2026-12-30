"""Decimal verification of each arm's worst and nearest-threshold sample per block."""
from decimal import localcontext
from check_r433 import verify
from r434 import SEEDS,SIZES,score
from pathlib import Path
import sys
import json
import numpy as np


def audit(root,seeds=SEEDS,arms='QKW'):
    rows = []
    with localcontext() as ctx:
        ctx.prec = 45
        for seed in seeds:
            for n in SIZES:
                with np.load(root/f'{seed}-{n}.npz') as f:
                    for a in arms:
                        policy,x = f[a],f['grid']
                        gap = score(x,policy)/f['opt']-1
                        for i in np.unique([gap.argmax(),abs(gap-.01).argmin()]):
                            value = verify(x[i],policy[i],continuous=True)
                            assert abs(float(value)-gap[i])<1e-12
                            rows.append(dict(seed=seed,n=n,arm=a,index=int(i),relative=str(value)))
    return rows


if __name__=='__main__':
    print(json.dumps(audit(Path(sys.argv[1])),indent=2))
