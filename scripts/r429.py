"""Run and audit turnover conditions with shared initial sessions."""
import sys
from pathlib import Path
import json
import numpy as np
from check_r427 import report, verdict
from r427 import main


def analyze(root):
    data = {k:report(root/str(k),True,k) for k in (0,2000,3000)}
    for seed in range(42901,42904):
        with np.load(root/'0'/f'{seed}.npz') as ref:
            for k in (2000,3000):
                with np.load(root/str(k)/f'{seed}.npz') as other:
                    for name in ref.files:
                        n = 20000 if name=='x' else 1
                        assert np.array_equal(ref[name][:n],other[name][:n])
    low = [r['lazy_saving']>=.05 for r in data[0]]
    high = [r['hybrid_saving']>=.05 and r['relative']<=.01 for r in data[3000]]
    return dict(stable=verdict(low),turnover=verdict(high),
                joint=verdict([a and b for a,b in zip(low,high)]),data=data)


if __name__=='__main__':
    root = Path(sys.argv[1])
    if len(sys.argv)==3:
        root.mkdir()
        for k in (2000,0,3000):
            main(root/str(k),Path(sys.argv[2]),'LPT',k)
    result = analyze(root)
    with (root/'summary.json').open('x') as f:
        print(json.dumps(result,indent=2),file=f)
