#!/usr/bin/env python3
"""Independent structure, text-rendering, leakage and closure audit for R63 H3 confirmation."""
import argparse,collections,hashlib,itertools,json
from pathlib import Path
REL=('contains','precedes','assigned_to','derived_from')
SCHEMA_LIST=tuple(itertools.permutations(REL,3))
SCHEMAS=set(SCHEMA_LIST)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def closure(facts,rule):
 b1,b2,head=rule['body1'],rule['body2'],rule['head']
 left={(f['source'],f['target']) for f in facts if f['relation']==b1}
 right={(f['source'],f['target']) for f in facts if f['relation']==b2}
 return {(head,s,t) for s,m in left for m2,t in right if m==m2}
def audit(train,dev,confirm,manifest):
 errors=[];cells=collections.Counter();labels=collections.Counter();templates={k:collections.Counter() for k in ('fact','rule','query')};factrel=collections.Counter();
 train_ids={e for r in train for e in r['entities']};dev_ids={e for r in dev for e in r['entities']};conf_ids={e for r in confirm for e in r['entities']}
 if len(confirm)!=4800:errors.append('row_count')
 if len({r['cluster_id'] for r in confirm})!=len(confirm):errors.append('duplicate_cluster_id')
 if train_ids&conf_ids:errors.append('train_entity_overlap')
 if dev_ids&conf_ids:errors.append('dev_entity_overlap')
 fact_ids=set();query_ids=set()
 for i,row in enumerate(confirm):
  if row['split']!='confirmation' or row['seed']!=6312:errors.append(f'split_seed:{i}')
  schema=(row['rule']['body1'],row['rule']['body2'],row['rule']['head'])
  if schema not in SCHEMAS:errors.append(f'schema:{i}')
  if row['schema_id']>=len(SCHEMA_LIST) or schema!=SCHEMA_LIST[row['schema_id']]:errors.append(f'schema_id_mapping:{i}')
  cell=(row['schema_id'],row['path_orientation']);cells[cell]+=1
  if (row['schema_id']>=24 or row['path_orientation'] not in ('forward','reverse')):errors.append(f'cell_key:{i}')
  r=row['rule'];rt=r['template_id'];templates['rule'][rt]+=1
  if len(row['entities'])!=14 or len(set(row['entities']))!=14:errors.append(f'entity_cardinality:{i}')
  if rt not in range(12,16):errors.append(f'rule_template:{i}')
  if manifest['rule_templates'][rt].format(p1=r['body1'],p2=r['body2'],p3=r['head'])!=r['text']:errors.append(f'rule_render:{i}')
  edges=[]
  if len(row['facts'])!=8 or len(row['queries'])!=2:errors.append(f'row_width:{i}')
  for f in row['facts']:
   ft=f['template_id'];templates['fact'][ft]+=1;factrel[(f['relation'],ft)]+=1
   if ft not in range(12,16):errors.append(f'fact_template:{i}')
   if f['source'] not in row['entities'] or f['target'] not in row['entities']:errors.append(f'endpoint:{i}')
   if manifest['fact_templates'][f['relation']][ft].format(a=f['source'],b=f['target'])!=f['text']:errors.append(f'fact_render:{i}')
   if f['fact_id'] in fact_ids:errors.append(f'duplicate_fact_id:{i}')
   fact_ids.add(f['fact_id']);edges.append((f['relation'],f['source'],f['target']))
  derived=closure(row['facts'],r)
  for q in row['queries']:
   qt=q['template_id'];templates['query'][qt]+=1
   if qt not in range(12,16):errors.append(f'query_template:{i}')
   if manifest['query_templates'][qt].format(p=q['predicate'],a=q['source'],b=q['target'])!=q['text']:errors.append(f'query_render:{i}')
   if q['query_id'] in query_ids:errors.append(f'duplicate_query_id:{i}')
   query_ids.add(q['query_id'])
   expected=(q['predicate'],q['source'],q['target']) in derived
   gold=q['answer']=='TRUE';labels[q['answer']]+=1
   if expected!=gold:errors.append(f'closure_label:{i}')
   if (q['proof_depth']==1)!=gold:errors.append(f'proof_depth:{i}')
  if sorted(q['answer'] for q in row['queries'])!=['TRUE','UNKNOWN']:errors.append(f'paired_labels:{i}')
 if any(v!=100 for v in cells.values()) or len(cells)!=48:errors.append('schema_orientation_balance')
 rule_cells=collections.Counter((r['schema_id'],r['path_orientation'],r['rule']['template_id']) for r in confirm)
 if any(v!=25 for v in rule_cells.values()) or len(rule_cells)!=192:errors.append('rule_template_crossing')
 if set(templates['rule'])!=set(range(12,16)) or set(templates['fact'])!=set(range(12,16)) or set(templates['query'])!=set(range(12,16)):errors.append('template_coverage')
 return {'status':'PASS' if not errors else 'FAIL','errors':len(errors),'first_errors':errors[:30],'confirmation_rows':len(confirm),'cells':len(cells),'cell_min':min(cells.values()) if cells else 0,'cell_max':max(cells.values()) if cells else 0,'rule_template_cell_count':len(rule_cells),'rule_template_cell_min':min(rule_cells.values()) if rule_cells else 0,'rule_template_cell_max':max(rule_cells.values()) if rule_cells else 0,'labels':dict(labels),'template_counts':{k:dict(v) for k,v in templates.items()},'fact_relation_counts':dict(collections.Counter(f['relation'] for r in confirm for f in r['facts'])),'train_confirmation_entity_overlap':len(train_ids&conf_ids),'dev_confirmation_entity_overlap':len(dev_ids&conf_ids)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--dev',required=True);p.add_argument('--confirmation',required=True);p.add_argument('--report',required=True);a=p.parse_args()
 tr=read(a.train);dv=read(a.dev);co=read(a.confirmation);m=json.loads(Path('experiments/r63_text_to_graph/template_manifest_v1.json').read_text());r=audit(tr,dv,co,m);r.update({'train_sha256':sha(a.train),'dev_sha256':sha(a.dev),'confirmation_sha256':sha(a.confirmation),'manifest_sha256':sha('experiments/r63_text_to_graph/template_manifest_v1.json')});Path(a.report).write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps({k:r[k] for k in ('status','errors','confirmation_rows','labels','train_confirmation_entity_overlap','dev_confirmation_entity_overlap')},sort_keys=True));
 if r['status']!='PASS':raise SystemExit(1)
if __name__=='__main__':main()
