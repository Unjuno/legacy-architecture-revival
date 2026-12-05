#!/usr/bin/env python3
"""Independent structural and semantic audit for a train-only R63 archive."""
from __future__ import annotations
import argparse, hashlib, itertools, json, random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'experiments/r63_text_to_graph/template_manifest_v1.json'
REL=('contains','precedes','assigned_to','derived_from')
SCHEMAS=(('contains','precedes','derived_from'),('assigned_to','contains','derived_from'),('precedes','assigned_to','contains'))

def sha(b: bytes)->str:return hashlib.sha256(b).hexdigest()
def independent_row(i:int,seed:int,m:dict)->dict:
    rng=random.Random(f'r63-v1:{seed}:{i}')
    prefix=f'tr{seed%10000:04d}_{i:06d}_'; e=[prefix+f'e{j}' for j in range(8)]
    p,q,h=SCHEMAS[i%len(SCHEMAS)]
    facts=[(p,e[0],e[1]),(q,e[1],e[2]),('contains',e[3],e[4]),('precedes',e[5],e[6]),('assigned_to',e[6],e[7]),('derived_from',e[4],e[5])]
    rng.shuffle(facts[2:]) # output order is independently reconstructed below
    # Reproduce generator's list shuffle exactly without sharing its helper.
    distract=[('contains',e[3],e[4]),('precedes',e[5],e[6]),('assigned_to',e[6],e[7]),('derived_from',e[4],e[5])]
    rng=random.Random(f'r63-v1:{seed}:{i}')
    # The generator consumes this shuffle before choosing the query.
    rng.shuffle(distract)
    facts=[(p,e[0],e[1]),(q,e[1],e[2]),*distract]
    yes=(i%2==0); target=(h,e[0],e[2]); candidates=[(h,a,b) for a,b in itertools.permutations(e,2)]
    query=rng.choice([target] if yes else [x for x in candidates if x!=target])
    ff=i%8; rf=(i//8)%8; qf=(i//64)%8
    fact_items=[]
    for rel,a,b in facts:
        tid=ff; sent=m['fact_templates'][rel][tid].format(a=a,b=b)
        fact_items.append({'text':sent,'gold_edge':[rel,a,b],'template_id':tid})
    rid=rf; rtext=m['rule_templates'][rid].format(p1=p,p2=q,p3=h)
    qid=qf; qtext=m['query_templates'][qid].format(p=query[0],a=query[1],b=query[2])
    return {'id':sha(f'{seed}:{i}'.encode())[:20],'split':'train','seed':seed,
      'families':{'fact':ff,'rule':rf,'query':qf},'entities':e,'facts':fact_items,
      'rule':{'text':rtext,'template_id':rid,'body':[[p,'X','Y'],[q,'Y','Z']],'head':[h,'X','Z']},
      'query':{'text':qtext,'template_id':qid,'atom':list(query)},'answer':'TRUE' if yes else 'UNKNOWN','proof_depth':1 if yes else 0}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--input',required=True);ap.add_argument('--report',required=True);a=ap.parse_args()
    raw=Path(a.input).read_bytes();rows=[json.loads(x) for x in raw.splitlines() if x]
    m=json.loads(MANIFEST.read_text()); bad=[]; answers={'TRUE':0,'UNKNOWN':0}; rels={r:0 for r in REL};orient={r:[0,0] for r in REL}; families={x:set() for x in ('fact','rule','query')}; ids=set(); fact_ids=set(); cluster=set()
    for i,row in enumerate(rows):
        if row['id'] in ids:bad.append((i,'duplicate_id'))
        ids.add(row['id']); cluster.add((row['seed'],row['id']))
        exp=independent_row(i,row['seed'],m)
        if row!=exp:bad.append((i,'independent_row_mismatch'))
        if row['answer'] not in answers:bad.append((i,'unknown_label'))
        else:answers[row['answer']]+=1
        for k,v in row['families'].items():
            if k not in families or not 0<=v<8:bad.append((i,'family_out_of_train_range'))
            else:families[k].add(v)
        for f in row['facts']:
            r,a0,b0=f['gold_edge'];rels[r]+=1
            if a0<b0:orient[r][0]+=1
            else:orient[r][1]+=1
            if not f['text'] or f['text'].count(a0)==0 or f['text'].count(b0)==0:bad.append((i,'entity_surface_missing'))
            if (r,a0,b0) in fact_ids:bad.append((i,'duplicate_edge_global'))
            fact_ids.add((r,a0,b0))
        rule=row['rule']; r1,a1,b1=rule['body'][0];r2,b2,c2=rule['body'][1]; rh,x,z=rule['head']
        truth=(r1,r2,rh)==SCHEMAS[i%len(SCHEMAS)] and b1==b2=='Y' and (a1,x)==('X','X') and (c2,z)==('Z','Z')
        if not truth:bad.append((i,'rule_schema_invalid'))
        # Positive query must be the one derived atom; UNKNOWN queries must not equal it.
        target=(rh,row['entities'][0],row['entities'][2]); qtuple=tuple(row['query']['atom'])
        if (row['answer']=='TRUE') != (qtuple==target):bad.append((i,'answer_oracle_mismatch'))
    report={'rows':len(rows),'sha256':sha(raw),'manifest_sha256':sha(MANIFEST.read_bytes()),'answers':answers,
      'relation_counts':rels,'orientation_counts':orient,'family_coverage':{k:sorted(v) for k,v in families.items()},
      'unique_theory_ids':len(ids),'unique_fact_ids':len(fact_ids),'mismatches':len(bad),'first_errors':bad[:20],
      'decision':'PASS_TRAIN_STRUCTURE' if not bad else 'FAIL_TRAIN_STRUCTURE'}
    Path(a.report).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
