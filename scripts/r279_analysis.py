"""Matched supervision effect, keeping candidate features fixed."""
import json
import numpy as np
from r278_analysis import summarize

report,data = summarize(27901,279,('full_func',))
if 'full_func' in report:
    delta = np.array([(r['full_func']['hits']-r['full_coord']['hits'])*100/2**70
                      for r in data])
    rng = np.random.default_rng(279)
    draws = []
    for _ in range(20):
        ix = rng.integers(512,size=(1000,3,512))+512*np.arange(3)[None,:,None]
        draws.extend(delta[ix].mean((1,2)))
    lo,hi = np.quantile(draws,[.0125,.9875])
    report['supervision'] = dict(delta_pp=delta.mean(),ci=[lo,hi],
        by_seed_pp=delta.reshape(3,512).mean(1).tolist(),
        better=int(sum(delta>0)),worse=int(sum(delta<0)),
        decision='UNCERTAIN' if lo==hi else 'PASS' if lo>0 else 'FAIL' if hi<=0 else 'UNCERTAIN')
print(json.dumps(report,indent=2))
