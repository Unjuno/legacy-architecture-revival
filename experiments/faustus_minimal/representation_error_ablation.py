#!/usr/bin/env python3
"""Registered synthetic graph representation error ablation."""
import argparse,json,platform,random,statistics
from pathlib import Path
from representation_intervention import generate,predicts,edge_set

VARIANTS=('complete','drop_only','relabel_only','spurious_only','combined')

def corrupt(g,seed,variant):
    rng=random.Random(seed); out={u:[] for u in g}; all_nodes=set(g)
    for edges in g.values():all_nodes.update(v for _,_,v in edges)
    for u,edges in g.items():
        for edge in edges:
            label,inverse,v=edge
            if variant in ('drop_only','combined') and rng.random()<.25:continue
            if variant in ('relabel_only','combined') and rng.random()<.15:
                label=rng.choice(['I','D','S','C','F','V','X'])
            out[u].append((label,inverse,v))
    if variant in ('spurious_only','combined'):
        nodes=sorted(all_nodes)
        for _ in range(2):
            u=rng.choice(nodes);v=rng.choice(nodes)
            if u!=v:out.setdefault(u,[]).append((rng.choice(['I','D','S','C','F','V']),False,v))
    return out

def bootstrap(deltas,seed=20261203,reps=10000):
    rng=random.Random(seed);n=len(deltas);vals=[]
    for _ in range(reps):vals.append(sum(rng.choice(deltas) for _ in range(n))/n)
    vals.sort();return {'mean_delta':sum(deltas)/n,'ci95_low':vals[int(.025*reps)],'ci95_high':vals[int(.975*reps)],'replicates':reps,'seed':seed}

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--seeds',nargs='+',type=int,default=[1111,2222,3333]);a=p.parse_args();rows=[]
    for seed in a.seeds:
      for qi,(gold_graph,origins,target,label) in enumerate(generate(seed,100)):
        for vi,name in enumerate(VARIANTS):
          g=gold_graph if name=='complete' else corrupt(gold_graph,seed*10**7+qi*100+vi,name)
          gs=edge_set(gold_graph);rs=edge_set(g);pred=predicts(g,origins,target)
          rows.append(dict(seed=seed,query_id=qi,variant=name,gold=label,predicted=pred,correct=pred==label,gold_edges=len(gs),representation_edges=len(rs),edge_recall=len(gs&rs)/max(1,len(gs)),edge_precision=len(gs&rs)/max(1,len(rs))))
    summaries=[]
    for name in VARIANTS:
      x=[r for r in rows if r['variant']==name];tp=sum(r['gold'] and r['predicted'] for r in x);tn=sum(not r['gold'] and not r['predicted'] for r in x);fp=sum(not r['gold'] and r['predicted'] for r in x);fn=sum(r['gold'] and not r['predicted'] for r in x)
      summaries.append(dict(variant=name,n=len(x),accuracy=sum(r['correct'] for r in x)/len(x),positive_recall=tp/max(1,tp+fn),negative_specificity=tn/max(1,tn+fp),edge_recall=statistics.mean(r['edge_recall'] for r in x),edge_precision=statistics.mean(r['edge_precision'] for r in x),tp=tp,tn=tn,fp=fp,fn=fn))
    base={(r['seed'],r['query_id']):r['correct'] for r in rows if r['variant']=='complete'};intervals={}
    for name in VARIANTS[1:]:
      cur={(r['seed'],r['query_id']):r['correct'] for r in rows if r['variant']==name};deltas=[int(cur[k])-int(base[k]) for k in base];intervals[name]=bootstrap(deltas)
    per_seed=[]
    for seed in a.seeds:
      for name in VARIANTS:
       x=[r for r in rows if r['seed']==seed and r['variant']==name]
       per_seed.append(dict(seed=seed,variant=name,n=len(x),accuracy=sum(r['correct'] for r in x)/len(x),positive_recall=sum(r['gold'] and r['predicted'] for r in x)/max(1,sum(r['gold'] for r in x)),negative_specificity=sum(not r['gold'] and not r['predicted'] for r in x)/max(1,sum(not r['gold'] for r in x))))
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    manifest=dict(status='REGISTERED_SYNTHETIC_ERROR_ABLATION',python=platform.python_version(),seeds=a.seeds,queries_per_seed=100,variants=list(VARIANTS),rates={'edge_drop':.25,'surviving_edge_relabel':.15,'spurious_links':2},bootstrap={'reps':10000,'seed':20261203},limitations=['synthetic only; complete graph is oracle','not natural-language understanding nor learned extraction','no H2/H3 comparisons'])
    summary={'aggregate':summaries,'per_seed':per_seed,'paired_accuracy_difference_vs_complete':intervals}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');(out/'metrics.json').write_text(json.dumps(rows,indent=2)+'\n');(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
