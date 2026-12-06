#!/usr/bin/env python3
"""Synthetic H1 screening: fixed Figure-8 mechanism, varying graph quality."""
import argparse,json,platform,random,statistics
from pathlib import Path
from marker_states import propagate,propose_collisions


def add_path(g,prefix,origin,target,seq):
    cur=origin
    for i,(label,inverse) in enumerate(seq):
        nxt=target if i==len(seq)-1 else f'{prefix}_{i}'
        g.setdefault(cur,[]).append((label,inverse,nxt));cur=nxt

ELAB=[('I',False),('S',False),('C',False)]
REF=[('I',False)]

def generate(seed,nq=100):
    rng=random.Random(seed); examples=[]
    for qi in range(nq):
        positive=qi%2==0;g={};origins={'left':f'q{qi}_L','right':f'q{qi}_R'};target=f'q{qi}_J'
        if positive:
            add_path(g,f'q{qi}_l','q{qi}_L'.format(qi=qi),target,ELAB)
            add_path(g,f'q{qi}_r','q{qi}_R'.format(qi=qi),target,ELAB)
        elif qi%4==1:
            add_path(g,f'q{qi}_l',origins['left'],target,ELAB)
            add_path(g,f'q{qi}_r',origins['right'],target,REF)
        else:
            add_path(g,f'q{qi}_l',origins['left'],f'q{qi}_J1',ELAB)
            add_path(g,f'q{qi}_r',origins['right'],f'q{qi}_J2',ELAB)
        # Type- and label-irrelevant outgoing links exercise DFA focalization.
        for j in range(3):
            src=f'q{qi}_noise{j}'; dst=f'q{qi}_noise{j+1}'
            g.setdefault(src,[]).append((rng.choice(['X','Y']),False,dst))
        examples.append((g,origins,target,positive))
    return examples

def corrupt(g,seed,drop=.25,relabel=.15,spurious=2):
    rng=random.Random(seed);out={u:[] for u in g};all_nodes=set(g)
    for edges in g.values():
        all_nodes.update(v for _,_,v in edges)
    for u,edges in g.items():
        for label,inverse,v in edges:
            if rng.random()<drop:continue
            if rng.random()<relabel:label=rng.choice(['I','D','S','C','F','V','X'])
            out[u].append((label,inverse,v))
    nodes=sorted(all_nodes)
    for _ in range(spurious):
        u=rng.choice(nodes);v=rng.choice(nodes)
        if u!=v:out.setdefault(u,[]).append((rng.choice(['I','D','S','C','F','V']),False,v))
    return out

def predicts(g,origins,target):
    accepted=propagate(g,origins)
    return any(x['suggestion_class']=='Double Elaboration' and x['concept']==target for x in propose_collisions(accepted))

def edge_set(g):return {(u,e) for u,edges in g.items() for e in edges}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);ap.add_argument('--seeds',nargs='+',type=int,default=[101,202,303]);a=ap.parse_args();rows=[]
    for seed in a.seeds:
        for qi,(gold_graph,origins,target,label) in enumerate(generate(seed)):
            degraded=corrupt(gold_graph,seed*10000+qi)
            for name,g in [('complete_graph',gold_graph),('degraded_graph',degraded)]:
                pred=predicts(g,origins,target)
                rows.append(dict(seed=seed,query_id=qi,representation=name,gold=label,predicted=pred,correct=pred==label,gold_edges=len(edge_set(gold_graph)),representation_edges=len(edge_set(g)),edge_recall=len(edge_set(g)&edge_set(gold_graph))/max(1,len(edge_set(gold_graph))),edge_precision=len(edge_set(g)&edge_set(gold_graph))/max(1,len(edge_set(g)))))
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False);summary=[]
    for name in ('complete_graph','degraded_graph'):
        x=[r for r in rows if r['representation']==name];tp=sum(r['gold'] and r['predicted'] for r in x);tn=sum(not r['gold'] and not r['predicted'] for r in x);fp=sum(not r['gold'] and r['predicted'] for r in x);fn=sum(r['gold'] and not r['predicted'] for r in x)
        summary.append(dict(representation=name,n=len(x),accuracy=sum(r['correct'] for r in x)/len(x),positive_recall=tp/max(1,tp+fn),negative_specificity=tn/max(1,tn+fp),edge_recall=statistics.mean(r['edge_recall'] for r in x),edge_precision=statistics.mean(r['edge_precision'] for r in x),tp=tp,tn=tn,fp=fp,fn=fn))
    manifest=dict(status='SYNTHETIC_H1_SCREENING_NOT_CONFIRMATORY',python=platform.python_version(),seeds=a.seeds,queries_per_seed=100,positive_fraction=.5,task='detect Double Elaboration candidate at designated join',fixed_execution='same nine-state Figure-8 DFA and Table-3 proposer',representations={'complete_graph':'generator ground-truth edges','degraded_graph':'independent edge deletion p=.25, relabel p=.15 conditional on survival, plus up to 2 random spurious links/query'},limits=['hand-authored synthetic graph/task; not natural language or learned representation','gold graph is an oracle diagnostic, not deployable','no validation/test split because no parameters are trained','tests H1-style representation sensitivity only; not H2/H3','no confidence intervals; per-seed metrics retained in raw rows'])
    per_seed=[]
    for seed in a.seeds:
        for name in ('complete_graph','degraded_graph'):
            x=[r for r in rows if r['seed']==seed and r['representation']==name]
            per_seed.append(dict(seed=seed,representation=name,n=len(x),accuracy=sum(r['correct'] for r in x)/len(x),positive_recall=sum(r['gold'] and r['predicted'] for r in x)/max(1,sum(r['gold'] for r in x)),negative_specificity=sum(not r['gold'] and not r['predicted'] for r in x)/max(1,sum(not r['gold'] for r in x))))
    bypair={}
    for r in rows:bypair.setdefault((r['seed'],r['query_id']),{})[r['representation']]=r['correct']
    deltas=[int(v['complete_graph'])-int(v['degraded_graph']) for v in bypair.values()]
    brng=random.Random(20261203);boot=[]
    for _ in range(10000):boot.append(sum(brng.choice(deltas) for _ in deltas)/len(deltas))
    boot.sort();paired={'n_pairs':len(deltas),'accuracy_difference':sum(deltas)/len(deltas),'bootstrap_replicates':len(boot),'bootstrap_seed':20261203,'ci95_low':boot[249],'ci95_high':boot[9749]}
    manifest['corruption_sampling']='drop Bernoulli p=.25; for each surviving edge independently relabel Bernoulli p=.15'
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');(out/'metrics.json').write_text(json.dumps(rows,indent=2)+'\n');(out/'summary.json').write_text(json.dumps({'aggregate':summary,'per_seed':per_seed,'paired_bootstrap':paired},indent=2)+'\n');print(json.dumps({'aggregate':summary,'per_seed':per_seed,'paired_bootstrap':paired},indent=2))
if __name__=='__main__':main()
