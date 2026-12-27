"""Separate isolated worker measurements from shared active-trace charges."""
import json
from pathlib import Path
import sys
import numpy as np
from test_r366 import verify


def report(root):
    rows,old = verify(root)
    meta = json.loads((root/'meta.json').read_text())
    prior = json.loads(Path('results/r355/summary.json').read_text())['arms']['S']
    out = dict(arms={},tests={})
    times,accuracy = {},{}
    for a in 'CMTN':
        runs = [r for r in meta['runs'] if r['mode']==a]
        assert len(runs)==3
        p = [z[a] for z in rows]
        times[a] = np.array([np.median(r['execute']) for r in p])
        accuracy[a] = np.array([r['accuracy'] for r in p])
        out['arms'][a] = dict(bytes=runs[0]['bytes'],peak_kib=[r['peak_kib'] for r in runs],
            setup_ns=sum(r['setup_ns'] for r in runs),exact=sum(r['exact'] for r in p),
            accuracy=accuracy[a].mean(),by_seed=accuracy[a].reshape(3,128).mean(1).tolist(),
            execute_ns=times[a].sum(),words_per_s=len(p)*128*1e9/times[a].sum(),
            batch_ns_min_median_max=np.percentile(times[a],[0,50,100]).tolist(),
            **{k+'_ns':sum(r[k] for r in p) for k in ('retrieve','acquire','build')})
    c,m = out['arms']['C'],out['arms']['M']
    common = sum(r['common']+r.get('cal',0) for r in old)
    shared = common+c['setup_ns']+c['retrieve_ns']+c['acquire_ns']
    out.update(archived_prefix_cal_ns=common,shared_ns=shared,prior_fit_data_ns=prior['data']+sum(prior['fit']))
    c['charged_ns'] = shared+c['build_ns']+c['execute_ns']
    m['charged_ns'] = shared+m['setup_ns']+m['build_ns']+m['execute_ns']
    m['with_training_ns'] = m['charged_ns']+out['prior_fit_data_ns']
    ix = np.random.default_rng(366).integers(8,size=(10000,3,8))+np.arange(3)[None,:,None]*8
    for metric,limit in [('accuracy',-.01),('speed',2)]:
        if metric=='accuracy':
            x,y = accuracy['M'],accuracy['C']
        else:
            x,y = times['N'],times['T']
        def contrast(a,b):
            return a-b if metric=='accuracy' else a/b
        u,v = [a.reshape(24,16).mean(1)[ix].mean((1,2)) for a in (x,y)]
        lo,hi = np.quantile(contrast(u,v),[.005,.995])
        decision = ('UNCERTAIN' if lo==hi else 'PASS' if lo>=limit else
                    'FAIL' if hi<limit else 'UNCERTAIN')
        out['tests'][metric] = dict(estimate=contrast(x.mean(),y.mean()),lo=lo,hi=hi,decision=decision,
             by_seed=contrast(x.reshape(3,128).mean(1),y.reshape(3,128).mean(1)).tolist())
    return out


if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),indent=2))
