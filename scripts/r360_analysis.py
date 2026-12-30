"""Fixed-bank paired decisions and end-to-end charges."""
import gzip
import json
from pathlib import Path
import sys
import numpy as np
from test_r310 import equivalent


def coverage(r,bank):
    t,b = r['gold']
    pool = np.frombuffer(bytes.fromhex(r[bank]['pool']),np.uint8).reshape(1024,12)
    return any(equivalent(bytes(u),t+[b]) for u in pool[:,1:])


def report(root):
    meta = json.loads((root/'meta.json').read_text())
    with gzip.open(root/'tasks.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    assert len(rows)==768
    out = dict(arms={},contrasts={})
    exact = {}
    banks = {k:np.array([coverage(r,k) for r in rows]) for k in ('Cbank','Qbank')}
    for a in 'CQAW':
        bank = 'Cbank' if a in 'CA' else 'Qbank'
        e = exact[a] = np.array([r[a]['exact'] for r in rows],int)
        assert np.all(e<=banks[bank])
        local = [r['common']+r[bank]['retrieve']+sum(r[a][k] for k in ('acquire','select','execute'))
                 for r in rows]
        total = meta['setup']+sum(local)+sum(r.get('cal',0) for r in rows)
        out['arms'][a] = dict(covered=int(banks[bank].sum()),exact=int(e.sum()),
            by_seed=e.reshape(3,256).sum(1).tolist(),accuracy=np.mean([r[a]['correct'] for r in rows])/128,
            retrieve_ns=sum(r[bank]['retrieve'] for r in rows),acquire_ns=sum(r[a]['acquire'] for r in rows),
            total_ns=total,local_ns_min_median_max=np.percentile(local,[0,50,100]).tolist())
    ix = np.random.default_rng(360).integers(16,size=(10000,3,16))+np.arange(3)[None,:,None]*16
    for a,b in ('WQ','AC','WA','WC'):
        d = exact[a]-exact[b]
        rec = out['contrasts'][a+'-'+b] = dict(delta=d.mean(),gains=int(sum(d>0)),
            losses=int(sum(d<0)),unchanged=int(sum(d==0)),
            different_trace=sum(r[a]['trace']!=r[b]['trace'] for r in rows))
        if a+b=='WC':
            continue
        lo,hi = np.quantile(d.reshape(48,16).mean(1)[ix].mean((1,2)),[.005,.995])
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=.01 else
                    'FAIL' if hi<.01 else 'UNCERTAIN')
        rec.update(lo=lo,hi=hi,decision=decision)
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
