#!/usr/bin/env python3
"""Finite bank/switch mechanics model; not a SHRUTI circuit simulator."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, subprocess, time, resource
from collections import deque
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SEEDS=(17,29,43); KS=(1,2,4,8); ENTITIES=tuple(f'e{i}' for i in range(6)); PREDS=tuple(f'p{i}' for i in range(8))

def make(seed):
    rng=random.Random(seed)
    # Ensure two genuine conjunctions, duplicate collapse, and capacity saturation.
    facts=[('p0','e0'),('p0','e0'),('p0','e1'),('p0','e2'),('p0','e3'),('p0','e4'),('p0','e5')]
    rules=[{'id':0,'left':['p0','?x'],'right':['p0','?y'],'out':['p1','?x']},
           {'id':1,'left':['p1','?x'],'right':['p0','?x'],'out':['p2','?x']}]
    for i in range(2,30):
        a,b,c=rng.sample(PREDS,3)
        rules.append({'id':i,'left':[a,'?x'],'right':[b,'?x'],'out':[c,'?x']})
    queries=[[p,e] for p in PREDS for e in ENTITIES]
    return {'seed':seed,'entities':list(ENTITIES),'predicates':list(PREDS),'facts':[list(x) for x in facts],'rules':rules,'queries':queries}

def oracle(t):
    active=set(tuple(x) for x in t['facts'])
    changed=True; passes=0
    while changed:
        changed=False; passes+=1
        for r in t['rules']:
            lp,lv=r['left']; rp,rv=r['right']; op,ov=r['out']
            for x in t['entities']:
                for y in t['entities']:
                    env={lv:x,rv:y}
                    if (lp,x) in active and (rp,y) in active:
                        val=env[ov] if ov.startswith('?') else ov
                        z=(op,val)
                        if z not in active: active.add(z); changed=True
    return active,passes

def bounded(t,k):
    active=set(); banks={p:[] for p in t['predicates']}; ignored=[]; duplicate_events=[]; firing_events=[]
    queue=deque(); joins=0; firings=0
    def insert(atom,source):
        p,e=atom
        if atom in active:
            duplicate_events.append({'atom':list(atom),'source':source}); return False
        if len(banks[p])>=k: ignored.append({'atom':list(atom),'source':source}); return False
        active.add(atom); banks[p].append(e); queue.append(atom); return True
    for ix,f in enumerate(t['facts']): insert(tuple(f),f'fact:{ix}')
    while queue:
        p,e=queue.popleft()
        # Evaluate each two-literal rule when either side becomes active;
        # enumerate the six-by-six join space and insert consequents FIFO.
        for r in t['rules']:
            lp,lv=r['left']; rp,rv=r['right']; op,ov=r['out']
            for x in t['entities']:
                for y in t['entities']:
                    joins+=1
                    if (lp,x) not in active or (rp,y) not in active: continue
                    env={lv:x,rv:y}; val=env[ov] if ov.startswith('?') else ov
                    out=(op,val)
                    if out not in active:
                        firings+=1; firing_events.append({'rule_id':r['id'],'left_atom':[lp,x],'right_atom':[rp,y],'consequent_atom':list(out)}); insert(out,f"rule:{r['id']}")
    return {'active':active,'banks':banks,'ignored':ignored,'duplicate_events':duplicate_events,'firing_events':firing_events,'joins':joins,'firings':firings}

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def run(out,commit):
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
    if head!=commit or dirty: raise RuntimeError(f'clean frozen commit required: {head} dirty={bool(dirty)}')
    if out.exists() and any(out.iterdir()): raise FileExistsError(out)
    out.mkdir(parents=True,exist_ok=True); start=time.perf_counter()
    theories=[make(s) for s in SEEDS]; (out/'theories.json').write_text(json.dumps(theories,separators=(',',':'))+'\n')
    rows=[]; summaries=[]; event_rows=[]
    for t in theories:
        gold,_=oracle(t); seedsum=[]
        for k in KS:
            got=bounded(t,k); correct=sum(((p,e) in got['active'])==((p,e) in gold) for p,e in t['queries'])
            event_rows.append({'seed':t['seed'],'k':k,'banks':{p:list(got['banks'][p]) for p in PREDS},
                               'active_atoms':[list(a) for a in sorted(got['active'])],
                               'ignored_events':got['ignored'],'duplicate_events':got['duplicate_events'],'firing_events':got['firing_events'],
                               'join_checks':got['joins'],'rule_firings':got['firings']})
            for qi,(p,e) in enumerate(t['queries']):
                rows.append({'seed':t['seed'],'k':k,'query_id':qi,'query':[p,e],'oracle':(p,e) in gold,'prediction':(p,e) in got['active']})
            seedsum.append({'k':k,'answers_correct':correct,'total_queries':len(t['queries']),'active':len(got['active']),'ignored':len(got['ignored']),'duplicates_collapsed':len(got['duplicate_events']),'join_checks':got['joins'],'rule_firings':got['firings'],'active_by_predicate':{p:len(got['banks'][p]) for p in PREDS}})
        summaries.append({'seed':t['seed'],'rules':len(t['rules']),'facts':len(t['facts']),'queries':len(t['queries']),'oracle_closure_size':len(gold),'k_summaries':seedsum})
    (out/'query_results.jsonl').write_text('\n'.join(json.dumps(x,separators=(',',':')) for x in rows)+'\n')
    (out/'bank_events.jsonl').write_text('\n'.join(json.dumps(x,separators=(',',':')) for x in event_rows)+'\n')
    summary={'status':'MECHANICS_PASS' if all(x['k_summaries'][-1]['answers_correct']==48 for x in summaries) else 'MECHANICS_FAIL','claim_scope':'finite bank/switch semantics only','h1_h2_h3':False,'seeds':list(SEEDS),'k_values':list(KS),'rows':len(rows),'seed_summaries':summaries,'wall_seconds_descriptive':time.perf_counter()-start,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'environment':{'python':platform.python_version(),'platform':platform.platform(),'cpu':platform.processor(),'logical_cpus':os.cpu_count()}}
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (out/'environment.json').write_text(json.dumps({'commit':head,'python':platform.python_version(),'source':'project-generated synthetic'},indent=2)+'\n')
    files=[f'{digest(p)}  {p.name}' for p in sorted(out.iterdir()) if p.is_file() and p.name!='SHA256SUMS']; (out/'SHA256SUMS').write_text('\n'.join(files)+'\n')
    print(json.dumps(summary,indent=2))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--run',type=Path,required=True); ap.add_argument('commit'); a=ap.parse_args(); run(a.run,a.commit)
if __name__=='__main__': main()
