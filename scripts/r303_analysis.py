"""Cold costs and paired task uncertainty conditional on this host."""
import json
from pathlib import Path
import sys
import numpy as np

rows = list(map(json.loads,(Path(sys.argv[1])/'runs.jsonl').read_text().splitlines()))
assert len(rows)==78
report = dict(blocks=[],modes={},numpy=np.__version__)
times = {}
for a in '45R6':
    data = sorted((r for r in rows if r['mode']==a),key=lambda r:r['key'])
    counts = set((r['graphs'],r['languages']) for r in data)
    assert len(counts)==1
    graphs,langs = counts.pop()
    x = np.array([[r['peak_KiB'],(r['setup_ns']+r['scan_ns'])/1e6,
                   r['setup_ns']/1e6,r['scan_ns']/1e6] for r in data])
    assert np.all(x>0)
    times[a] = x
    summary = {k:[v.mean(),*np.quantile(v,[0,.5,1])] for k,v in
               zip(('peak_KiB','cold_ms','setup_ms','scan_ms'),x.T)}
    if a!='R':
        summary.update(topologies=graphs,languages=langs,endpoint_bytes=511*graphs)
    report['modes'][a] = summary
for j in range(3):
    seed = 30001+j
    ix = np.random.default_rng(seed).integers(12,size=(10000,12))+12*j
    ix = np.vstack((np.arange(12)+12*j,ix))
    ratio = times['5'][ix].sum(1)/times['R'][ix].sum(1)
    block = dict(seed=seed)
    for k,v in zip(('H02','H09'),ratio.T):
        block[k] = [v[0],*np.quantile(v[1:],[.005,.995])]
    report['blocks'].append(block)
for k,cut in [('H02',.5),('H09',1)]:
    _,lo,hi = np.array([b[k] for b in report['blocks']]).T
    report[k] = 'PASS' if all(hi<=cut) else 'FAIL' if all(lo>cut) else 'UNCERTAIN'
print(json.dumps(report,indent=2))
