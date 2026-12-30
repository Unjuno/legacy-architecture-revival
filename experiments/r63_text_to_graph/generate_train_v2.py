#!/usr/bin/env python3
"""R63-v2 train-only generator; separate from preserved v1 attempt."""
from __future__ import annotations
import argparse, hashlib, itertools, json, random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
MANIFEST=ROOT/'experiments/r63_text_to_graph/template_manifest_v1.json'
SCHEMAS=(('contains','precedes','derived_from'),('assigned_to','contains','derived_from'),('precedes','assigned_to','contains'))

def row(i:int,seed:int,m:dict)->dict:
    rng=random.Random(f'r63-v2:{seed}:{i}')
    prefix=f'tr{seed%10000:04d}_{i:06d}_'; e=[prefix+f'e{j}' for j in range(8)]
    p,q,h=SCHEMAS[i%len(SCHEMAS)]
    reverse=(i//4)%2==1
    head,mid,tail=(e[2],e[1],e[0]) if reverse else (e[0],e[1],e[2])
    edges=[(p,head,mid),(q,mid,tail),('contains',e[3],e[4]),('precedes',e[5],e[6]),('assigned_to',e[6],e[7]),('derived_from',e[4],e[5])]
    distractors=edges[2:]; rng.shuffle(distractors); edges=edges[:2]+distractors
    yes=i%2==0; target=(h,head,tail); candidates=[(h,a,b) for a,b in itertools.permutations(e,2)]
    query=rng.choice([target] if yes else [z for z in candidates if z!=target])
    ff=i%8; rf=(i//8)%8; qf=(i//64)%8
    facts=[]
    for rel,a,b in edges:
        facts.append({'text':m['fact_templates'][rel][ff].format(a=a,b=b),'gold_edge':[rel,a,b],'template_id':ff})
    rule=m['rule_templates'][rf].format(p1=p,p2=q,p3=h)
    question=m['query_templates'][qf].format(p=query[0],a=query[1],b=query[2])
    return {'id':hashlib.sha256(f'{seed}:{i}'.encode()).hexdigest()[:20],'split':'train','seed':seed,
      'families':{'fact':ff,'rule':rf,'query':qf},'entities':e,'facts':facts,
      'rule':{'text':rule,'template_id':rf,'body':[[p,'X','Y'],[q,'Y','Z']],'head':[h,'X','Z']},
      'query':{'text':question,'template_id':qf,'atom':list(query)},'answer':'TRUE' if yes else 'UNKNOWN','proof_depth':1 if yes else 0}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);ap.add_argument('--count',type=int,default=12000);ap.add_argument('--seed',type=int,default=6302);a=ap.parse_args()
    m=json.loads(MANIFEST.read_text()); out=Path(a.output)
    if out.exists(): raise FileExistsError(out)
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('w') as f:
        for i in range(a.count): f.write(json.dumps(row(i,a.seed,m),sort_keys=True)+'\n')
    b=out.read_bytes(); print(json.dumps({'rows':a.count,'sha256':hashlib.sha256(b).hexdigest(),'manifest_sha256':hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),'seed':a.seed},sort_keys=True))
if __name__=='__main__':main()
