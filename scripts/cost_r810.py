"""Exploratory linear-table break-even against fixed indexed reverse."""
from statistics import median
from r810 import Path,json,np,fixed,sizes

base = Path(__file__).resolve().parents[1]/'results'


def rows(study):
    return map(json.loads,(base/study/'runs.jsonl').read_text().splitlines())


if __name__=='__main__':
    samples = [[median(row[str(k)][m]) for m in ('cold_r','linear')]
               for row in rows('r810') for k in sizes]
    times = np.asarray(samples).reshape(16,64,2).mean(1)
    diff = times[:,0]-times[:,1]
    ix = np.random.default_rng(810).integers(16,size=(10000,16))
    ci = np.quantile(diff[ix].mean(1),[.025,.975])
    anchors = sum(sum(r[str(k)][m]) for s in ('r804','r806')
                  for r in rows(s) for k in sizes for m in fixed)
    costs = json.loads((base/'r810/construction.json').read_text())
    setup = median(r['load_ns']+r['linear_ns']+r['validation_ns'] for r in costs)
    result = dict(mean_saving_ns=diff.mean(),ci_ns=ci.tolist(),candidate_ns=anchors,
                  setup_proxy_ns=setup)
    for name,charge in [('reuse',setup),('fresh',setup+anchors)]:
        result[name] = dict(calls=int(np.ceil(charge/diff.mean())) if diff.mean()>0 else None,
                            net_seconds={k:(k*diff.mean()-charge)/1e9 for k in (100,10000,1000000)})
    print(json.dumps(result,indent=2))
