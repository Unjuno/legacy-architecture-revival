"""Bootstrap paired tasks, keeping the four timing rotations together."""
import json
from pathlib import Path
import sys
import numpy as np
from test_r266 import records

rows = list(records(Path(sys.argv[1])/'runs.jsonl'))
assert [r['key']//10000 for r in rows]==[s for s in range(27001,27004) for _ in range(128)]
voting = np.array([r['voting'] for r in rows])
setup = json.loads(Path('results/r270/meta.json').read_text())['setup_ns']/384
common = (np.mean([r['common_ns'] for r in rows])+setup)/1e6
out = dict(voting=int(voting.sum()),archived_common_ms=common)
times = {}
for n in (0,16,64,256):
    k = str(n)
    ms = np.array([[t for b,t in r['samples'] if b==n] for r in rows])/1e6
    times[n] = ms.mean(1)
    scores = np.array([r['hits'][k]/2**70 for r in rows])
    out[k] = dict(accuracy=scores.mean(),voting_accuracy=scores[voting].mean(),
                  exact=sum(r['exact'][k] for r in rows),mean_ms=ms.mean(),
                  voting_ms=ms[voting].mean(),projected_ms=common+ms.mean(),
                  min_median_max_ms=np.quantile(ms,[0,.5,1]).tolist(),
                  changed=sum(r['table'][k]!=r['table']['256'] for r in rows))
delta = np.array([100*(r['hits']['64']-r['hits']['256'])/2**70 for r in rows])
t,u = times[64],times[256]
rng = np.random.default_rng(271)
draws = []
for _ in range(40):
    ids = rng.integers(128,size=(5000,3,128))+128*np.arange(3)[None,:,None]
    idx = ids.reshape(5000,384)
    draws.append(np.stack([delta[idx].mean(1),t[idx].mean(1)/u[idx].mean(1)],axis=1))
bounds = np.quantile(np.vstack(draws),[.0125,.9875],axis=0)
for k,(lo,hi),point in zip(('gain_pp','time_ratio'),bounds.T,(delta.mean(),t.mean()/u.mean())):
    good,bad = (lo>=-.25,hi<-.25) if k=='gain_pp' else (hi<=.5,lo>.5)
    out[k] = dict(point=point,ci=[lo,hi],decision='UNCERTAIN' if lo==hi else
                  'PASS' if good else 'FAIL' if bad else 'UNCERTAIN')
out['wins_ties_losses'] = [int(sum(np.sign(delta)==s)) for s in (1,0,-1)]
out['by_seed_pp'] = delta.reshape(3,128).mean(1).tolist()
out['by_seed_ratio'] = (t.reshape(3,128).mean(1)/u.reshape(3,128).mean(1)).tolist()
print(json.dumps(out,indent=2))
