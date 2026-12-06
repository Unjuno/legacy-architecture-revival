#!/usr/bin/env python3
"""Independent structural, text-rendering, split and closure audit for R64 dev."""
import argparse,collections,hashlib,itertools,json
from pathlib import Path
REL=('contains','precedes','assigned_to','derived_from');SCHEMAS=tuple(itertools.permutations(REL,3))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def closure(facts,rule):
 l={(f['source'],f['target']) for f in facts if f['relation']==rule['body1']};r={(f['source'],f['target']) for f in facts if f['relation']==rule['body2']};return {(rule['head'],s,t) for s,m in l for m2,t in r if m==m2}
def main():
 p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--r63-dev',required=True);p.add_argument('--r63-confirmation',required=True);p.add_argument('--development',required=True);p.add_argument('--report',required=True);a=p.parse_args()
 tr,dv,old,rows=map(read,(a.train,a.r63_dev,a.r63_confirmation,a.development));m=json.loads(Path('experiments/r63_text_to_graph/template_manifest_r64_v1.json').read_text());errors=[];cells=collections.Counter();labels=collections.Counter();templates={k:collections.Counter() for k in ('fact','rule','query')};overlap={}
 oldsets={'train':{e for x in tr for e in x['entities']},'R63_dev':{e for x in dv for e in x['entities']},'R63_confirmation':{e for x in old for e in x['entities']}}
 ids={k:{x['cluster_id'] for x in rr} for k,rr in [('train',tr),('R63_dev',dv),('R63_confirmation',old)]}
 for k,vals in oldsets.items():overlap[k]=len(vals & {e for x in rows for e in x['entities']})
 if len(rows)!=4800:errors.append('row_count')
 if overlap!={'train':0,'R63_dev':0,'R63_confirmation':0}:errors.append('entity_overlap')
 if any(set(x['cluster_id'] for x in rows)&v for v in ids.values()):errors.append('cluster_id_overlap')
 factids=set();queryids=set()
 for i,r in enumerate(rows):
  if r['seed']!=6416 or r['split']!='development':errors.append(f'split_seed:{i}')
  if r['schema_id']>=24 or tuple(r['rule'][k] for k in ('body1','body2','head'))!=SCHEMAS[r['schema_id']]:errors.append(f'schema:{i}')
  if r['path_orientation'] not in ('forward','reverse'):errors.append(f'orientation:{i}')
  cells[(r['schema_id'],r['path_orientation'])]+=1
  if len(r['entities'])!=14 or len(set(r['entities']))!=14:errors.append(f'entities:{i}')
  rt=r['rule']['template_id'];templates['rule'][rt]+=1
  if rt not in range(16,20) or r['rule']['text']!=m['rule_templates'][rt].format(p1=r['rule']['body1'],p2=r['rule']['body2'],p3=r['rule']['head']):errors.append(f'rule:{i}')
  if len(r['facts'])!=8 or len(r['queries'])!=2:errors.append(f'width:{i}')
  for f in r['facts']:
   t=f['template_id'];templates['fact'][t]+=1
   if t not in range(16,20) or f['relation'] not in REL or f['source'] not in r['entities'] or f['target'] not in r['entities'] or f['source']==f['target']:errors.append(f'fact_fields:{i}')
   elif f['text']!=m['fact_templates'][f['relation']][t].format(a=f['source'],b=f['target']):errors.append(f'fact_render:{i}')
   if f['fact_id'] in factids:errors.append(f'fact_id:{i}')
   factids.add(f['fact_id'])
  der=closure(r['facts'],r['rule'])
  for q in r['queries']:
   t=q['template_id'];templates['query'][t]+=1;labels[q['answer']]+=1
   if t not in range(16,20) or q['text']!=m['query_templates'][t].format(p=q['predicate'],a=q['source'],b=q['target']):errors.append(f'query_render:{i}')
   if ((q['predicate'],q['source'],q['target']) in der) != (q['answer']=='TRUE'):errors.append(f'closure:{i}')
   if (q['proof_depth']==1)!=(q['answer']=='TRUE'):errors.append(f'proof_depth:{i}')
   if q['query_id'] in queryids:errors.append(f'query_id:{i}')
   queryids.add(q['query_id'])
  if sorted(q['answer'] for q in r['queries'])!=['TRUE','UNKNOWN']:errors.append(f'paired_label:{i}')
 if len(cells)!=48 or any(n!=100 for n in cells.values()):errors.append('cell_balance')
 if any(set(v)!=set(range(16,20)) for v in templates.values()):errors.append('template_coverage')
 if labels!={'TRUE':4800,'UNKNOWN':4800}:errors.append('label_balance')
 out={'status':'PASS' if not errors else 'FAIL','errors':len(errors),'first_errors':errors[:40],'rows':len(rows),'schema_orientation_cells':len(cells),'cell_min':min(cells.values()) if cells else 0,'cell_max':max(cells.values()) if cells else 0,'labels':dict(labels),'template_ids':{k:sorted(v) for k,v in templates.items()},'entity_overlaps':overlap,'train_sha256':sha(a.train),'r63_dev_sha256':sha(a.r63_dev),'r63_confirmation_sha256':sha(a.r63_confirmation),'development_sha256':sha(a.development),'manifest_sha256':sha('experiments/r63_text_to_graph/template_manifest_r64_v1.json')}
 Path(a.report).parent.mkdir(parents=True,exist_ok=True);Path(a.report).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({k:out[k] for k in ('status','errors','rows','cell_min','cell_max','labels','entity_overlaps')},sort_keys=True))
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
