#!/usr/bin/env python3
"""Single-host logical-work/traffic proxy for SHRUTI-CM5 placement choices."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, resource, subprocess, sys, time
from collections import defaultdict, deque
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SEEDS=(101,211,307,401,503,601,701,809,907,1009,1103,1201,1301,1409,1511,1601,1709,1801,1901,2003)
PARTITIONS=(4,8,16)
PREDICATES=64
ENTITIES=tuple(f'e{i:02d}' for i in range(16))
MAPPINGS=('random_predicates','component_colocation','degree_greedy')
MAX_DEPTH=8

def generate(seed):
    rng=random.Random(seed)
    rules=[]
    for consequent in range(1,PREDICATES):
        lo=max(0,consequent-4)
        antecedents=sorted(rng.sample(range(lo,consequent),rng.randint(1,min(4,consequent-lo))))
        for antecedent in antecedents:
            rules.append({'antecedent':antecedent,'consequent':consequent})
    facts=[]
    for pred in range(8):
        for ent in ENTITIES:
            if rng.random()<0.35:facts.append([pred,ent])
    return {'seed':seed,'predicates':PREDICATES,'entities':list(ENTITIES),'rules':rules,'facts':facts,
            'queries':[[p,e] for p in range(32,64) for e in ENTITIES],'max_depth':MAX_DEPTH}

def owner_map(kb,partitions,mapping):
    n=kb['predicates']; degree=[0]*n
    for r in kb['rules']:degree[r['antecedent']]+=1;degree[r['consequent']]+=1
    if mapping=='random_predicates':
        rng=random.Random(kb['seed']*1000003+partitions*97)
        return [rng.randrange(partitions) for _ in range(n)]
    if mapping=='degree_greedy':
        loads=[0]*partitions;owners=[0]*n
        for p in sorted(range(n),key=lambda x:(-degree[x],x)):
            o=min(range(partitions),key=lambda x:(loads[x],x));owners[p]=o;loads[o]+=degree[p]+1
        return owners
    parent=list(range(n))
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for r in kb['rules']:
        a,b=find(r['antecedent']),find(r['consequent'])
        if a!=b:parent[b]=a
    components=defaultdict(list)
    for p in range(n):components[find(p)].append(p)
    loads=[0]*partitions;owners=[0]*n
    for comp in sorted(components.values(),key=lambda c:(-sum(degree[p]+1 for p in c),min(c))):
        o=min(range(partitions),key=lambda x:(loads[x],x));weight=sum(degree[p]+1 for p in comp)
        for p in comp:owners[p]=o
        loads[o]+=weight
    return owners

def run_query(kb,owners,query,partitions):
    by_conseq=defaultdict(list)
    for rid,r in enumerate(kb['rules']):by_conseq[r['consequent']].append((rid,r['antecedent']))
    facts={tuple(x) for x in kb['facts']};work=[0]*partitions;messages=0;visits=0;checks=0;best_depth={}
    def visit(pred,entity,depth):
        nonlocal messages,visits,checks
        key=(pred,entity)
        if key in best_depth and best_depth[key]<=depth:return False
        best_depth[key]=depth;visits+=1;work[owners[pred]]+=1
        if (pred,entity) in facts:return True
        if depth>=kb['max_depth']:return False
        for _,antecedent in by_conseq[pred]:
            checks+=1;work[owners[pred]]+=1
            if owners[pred]!=owners[antecedent]:messages+=1;work[owners[antecedent]]+=1
            if visit(antecedent,entity,depth+1):return True
        return False
    answer=visit(int(query[0]),query[1],0)
    return {'answer':answer,'predicate_visits':visits,'rule_checks':checks,'cross_owner_activations':messages,'partition_work':work}

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,required=True);ap.add_argument('commit');a=ap.parse_args()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
    if head!=a.commit or dirty:raise RuntimeError(f'clean frozen commit required: head={head} dirty={bool(dirty)}')
    if a.run.exists() and any(a.run.iterdir()):raise FileExistsError(a.run)
    a.run.mkdir(parents=True,exist_ok=True);t0=time.perf_counter()
    theories=[generate(s) for s in SEEDS];(a.run/'theories.json').write_text(json.dumps(theories,separators=(',',':'))+'\n')
    rows=[];summaries=[]
    for kb in theories:
      for pcount in PARTITIONS:
       for mapping in MAPPINGS:
        owners=owner_map(kb,pcount,mapping);work=[0]*pcount;messages=visits=checks=correct=0
        for qi,q in enumerate(kb['queries']):
            obs=run_query(kb,owners,q,pcount)
            rows.append({'seed':kb['seed'],'partitions':pcount,'mapping':mapping,'query_id':qi,'query':q,**obs})
            messages+=obs['cross_owner_activations'];visits+=obs['predicate_visits'];checks+=obs['rule_checks'];correct+=int(obs['answer'])
            work=[x+y for x,y in zip(work,obs['partition_work'])]
        mean=sum(work)/pcount;ratio=(max(work)/mean) if mean else 1.0
        summaries.append({'seed':kb['seed'],'partitions':pcount,'mapping':mapping,'query_count':len(kb['queries']),'positive_answers':correct,'predicate_visits':visits,'rule_checks':checks,'cross_owner_activations':messages,'payload_bytes_upper_bound':16*messages,'partition_work':work,'max_mean_work_ratio':ratio})
    (a.run/'query_traces.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows))
    status={'status':'EXECUTED_PENDING_INDEPENDENT_VERIFICATION','claim_scope':'logical partition work/message count only','h1_h2_h3':False,'seeds':list(SEEDS),'partitions':list(PARTITIONS),'mappings':list(MAPPINGS),'queries_per_seed':len(theories[0]['queries']),'max_depth':MAX_DEPTH,'rows':len(rows),'summary':summaries,'wall_seconds_descriptive':time.perf_counter()-t0,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'environment':{'python':platform.python_version(),'platform':platform.platform(),'cpu_model':platform.processor(),'logical_cpus':os.cpu_count(),'backend':'single-process Python; no accelerator'}}
    (a.run/'summary.json').write_text(json.dumps(status,indent=2)+'\n')
    (a.run/'environment.json').write_text(json.dumps({'commit':head,'runner':'experiments/shruti_cm5/mapping_cost.py','claim_scope':status['claim_scope'],'source':'Mani & Shastri 1994, MS-CIS-94-10, §§4.2–4.3, 5.2–5.4, Figures 4–8'},indent=2)+'\n')
    files=[f'{sha(f)}  {f.name}' for f in sorted(a.run.iterdir()) if f.is_file() and f.name!='SHA256SUMS']
    (a.run/'SHA256SUMS').write_text('\n'.join(files)+'\n');print(json.dumps({'status':status['status'],'rows':len(rows),'wall_s':status['wall_seconds_descriptive'],'peak_rss_kib':status['peak_rss_kib']},indent=2))
if __name__=='__main__':main()
