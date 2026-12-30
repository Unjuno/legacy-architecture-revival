"""Independent edge filtering, dispatch regret and paired seed analysis."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import t
from r615 import load_db,pools,batches,fit,arms,fixed,execute,score


def audit(root,archive):
    _,graph,_ = load_db(archive)
    children,bins = pools(graph)
    meta = json.loads((root/'meta.json').read_text())
    models = meta['models']
    for train in (True,False):
        path = root/('train.jsonl' if train else 'runs.jsonl')
        rows = list(map(json.loads,path.read_text().splitlines()))
        assert len(rows)==(80 if train else 96)
        if train:
            assert fit(rows)[0]==models
        for r,(seed,k,edits) in zip(rows,batches(bins,train),strict=True):
            parents = {ps[i] for u,ps,i in edits}
            assert (r['seed'],r['hub'],r['parents'])==(seed,k,len(parents))
            omitted = {u:i for u,ps,i in edits}
            assert len(omitted)==512
            expected = {p:[] for p in parents}
            for u,ps in graph.items():
                for i,p in enumerate(ps):
                    if p in parents and omitted.get(u)!=i:
                        expected[p].append(u)
            for a in fixed if train else arms:
                assert len(r[a])==7 and min(r[a])>0
                trial = {p:children[p].copy() for p in sorted(parents)}
                assert execute(trial,edits,a,models)==r['actions'][a] and trial==expected
    results = {}
    times = {a:np.median([r[a] for r in rows],axis=1)/1e6 for a in arms}
    best = np.minimum(times['list'],times['group'])
    results['oracle_ms'] = best.mean()
    pred = [i for i in range(513) if score(models['neural'],i)>0]
    results['neural_group_intervals'] = [i for i in range(513) if (i in pred)!=((i-1) in pred)]
    for a in arms:
        raw = np.array([r[a] for r in rows])/1e6
        stats = results[a] = dict(mean_ms=times[a].mean(),
            levels_ms=[times[a][[r['hub']==k for r in rows]].mean() for k in range(64,513,128)],
            range_ms=np.quantile(raw,[0,.5,1]).tolist())
        if a!='local':
            selected = np.array([times[r['actions'][a]][j] for j,r in enumerate(rows)])
            stats.update(group=sum(r['actions'][a]=='group' for r in rows),
                         best=int(sum(selected==best)),action_regret_ms=(selected-best).mean())
        print(a,stats)
    for a,b,target in [('stump','route',.1),('neural','stump',.05)]:
        delta = 1-times[a].reshape(24,4).mean(1)/times[b].reshape(24,4).mean(1)
        radius = t.ppf(.9875,23)*delta.std(ddof=1)/np.sqrt(24)
        lo,hi = delta.mean()-radius,delta.mean()+radius
        results[a].update(interval=[lo,delta.mean(),hi],status='PASS' if lo>=target else 'FAIL' if hi<target else 'UNCERTAIN')
        print(a,results[a]['status'],results[a]['interval'])
    results['action_differences'] = {a:sum(r['actions'][a]!=r['actions']['stump'] for r in rows)
                                      for a in ('route','neural','project')}
    print(results['action_differences'],results['neural_group_intervals'])
    path = root/'report.json'
    if path.exists():
        assert json.loads(path.read_text())==results
    else:
        path.write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]))
