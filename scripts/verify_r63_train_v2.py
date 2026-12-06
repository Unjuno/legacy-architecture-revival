#!/usr/bin/env python3
"""Independent audit for immutable R63-v2 train-only artifacts."""
from __future__ import annotations
import argparse, hashlib, itertools, json, random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]; MANIFEST=ROOT/'experiments/r63_text_to_graph/template_manifest_v1.json'
SCHEMAS=(('contains','precedes','derived_from'),('assigned_to','contains','derived_from'),('precedes','assigned_to','contains'))
def H(b:bytes)->str:return hashlib.sha256(b).hexdigest()

def reference(i:int,seed:int,m:dict)->dict:
    r=random.Random(f'r63-v2:{seed}:{i}'); pref='tr%04d_%06d_'%(seed%10000,i); es=[pref+'e%d'%j for j in range(8)]
    x,y,z=SCHEMAS[i%3]; rev=((i//4)%2)==1
    if rev: h,mid,t=es[2],es[1],es[0]
    else: h,mid,t=es[0],es[1],es[2]
    edge1=(x,h,mid); edge2=(y,mid,t)
    noise=[('contains',es[3],es[4]),('precedes',es[5],es[6]),('assigned_to',es[6],es[7]),('derived_from',es[4],es[5])]
    r.shuffle(noise); all_edges=[edge1,edge2]+noise
    label=i%2==0; gold=(z,h,t); all_q=[(z,a,b) for a,b in itertools.permutations(es,2)]
    q=r.choice([gold] if label else [q for q in all_q if q!=gold])
    fi=i%8; ri=(i//8)%8; qi=(i//64)%8
    ff=[{'text':m['fact_templates'][rel][fi].format(a=a,b=b),'gold_edge':[rel,a,b],'template_id':fi} for rel,a,b in all_edges]
    rt=m['rule_templates'][ri].format(p1=x,p2=y,p3=z); qt=m['query_templates'][qi].format(p=q[0],a=q[1],b=q[2])
    return {'id':H(f'{seed}:{i}'.encode())[:20],'split':'train','seed':seed,'families':{'fact':fi,'rule':ri,'query':qi},'entities':es,'facts':ff,
      'rule':{'text':rt,'template_id':ri,'body':[[x,'X','Y'],[y,'Y','Z']],'head':[z,'X','Z']},
      'query':{'text':qt,'template_id':qi,'atom':list(q)},'answer':'TRUE' if label else 'UNKNOWN','proof_depth':1 if label else 0}

def main():
    a=argparse.ArgumentParser();a.add_argument('--input',required=True);a.add_argument('--report',required=True);args=a.parse_args()
    b=Path(args.input).read_bytes(); rows=[json.loads(x) for x in b.splitlines() if x]; m=json.loads(MANIFEST.read_text())
    errs=[]; labels={'TRUE':0,'UNKNOWN':0}; rels={};dirs={}; fam={k:set() for k in ['fact','rule','query']}; tids=set(); per_label={}
    for i,row in enumerate(rows):
        if row!=reference(i,row['seed'],m): errs.append((i,'row_replay'))
        if row['id'] in tids: errs.append((i,'duplicate_id'))
        tids.add(row['id']); labels[row['answer']]=labels.get(row['answer'],0)+1
        per_label[row['answer']]=per_label.get(row['answer'],0)+1
        for k,v in row['families'].items():fam[k].add(v)
        for f in row['facts']:
            rel,a0,b0=f['gold_edge']; rels[rel]=rels.get(rel,0)+1
            # Direction is measured relative to the canonical entity ordering in the surface.
            orient=int(a0.split('e')[-1]) < int(b0.split('e')[-1]); dirs.setdefault(rel,[0,0])[0 if orient else 1]+=1
            if row['answer']=='TRUE' and row['query']['atom'][1]==row['entities'][0] and (rel,a0,b0)==(row['rule']['body'][0][0],row['entities'][0],row['entities'][1]): pass
    report={'decision':'PASS_TRAIN_STRUCTURE' if not errs else 'FAIL_TRAIN_STRUCTURE','rows':len(rows),'sha256':H(b),'manifest_sha256':H(MANIFEST.read_bytes()),'errors':len(errs),'first_errors':errs[:20],
      'labels':labels,'relation_counts':rels,'direction_counts':dirs,'family_coverage':{k:sorted(v) for k,v in fam.items()},'unique_ids':len(tids)}
    Path(args.report).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
