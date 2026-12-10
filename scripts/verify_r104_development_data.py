#!/usr/bin/env python3
"""Independent full integrity and one-step label audit for R104 development."""
from __future__ import annotations
import argparse, gzip, hashlib, itertools, json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REL=('contains','precedes','assigned_to','derived_from');SCHEMAS=tuple(itertools.permutations(REL,3));COUNT=4800
MANIFEST=ROOT/'experiments/r104_role_aware_pooling/template_manifest_v3.json'
def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def read_jsonl(path):
 p=Path(path);opener=gzip.open if p.suffix=='.gz' else open
 with opener(p,'rt',encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def expected_ids(split,seed,i):
 return ['r104_'+hashlib.sha256(f'LRAR-R104-v1|{split}|{seed}|{i}|entity|{j}'.encode()).hexdigest()[:12] for j in range(16)]
def expected_specs(schema,reverse,e):
 p1,p2,_=schema
 if reverse:a,m,c=e[2],e[1],e[0];d,n,f=e[5],e[4],e[3]
 else:a,m,c=e[0],e[1],e[2];d,n,f=e[3],e[4],e[5]
 rows={(p1,a,m,'primary_first'),(p2,m,c,'primary_second'),(p1,d,n,'alternate_first'),(p2,n,f,'alternate_second')}
 for j,r in enumerate(REL):
  forward=((j%2==0)!=reverse);left,right=e[6+2*j:8+2*j];src,dst=(left,right) if forward else (right,left);rows.add((r,src,dst,'background'))
 return rows
def nested_closure(edges,rule):
 p1,p2,p3=rule;out=set()
 for r1,s,m1 in edges:
  if r1!=p1:continue
  for r2,m2,t in edges:
   if r2==p2 and m1==m2:out.add((p3,s,t))
 return out
def audit_row(row,manifest):
 errors=[];i=row.get('cluster_index')
 if not isinstance(i,int) or not 0<=i<COUNT:return ['cluster_index_out_of_range']
 contract=manifest['generation_contract'];seed=int(contract['split_seeds']['development']);schema_i=i%24;schema=SCHEMAS[schema_i];ori=(i//24)%2;reverse=bool(ori);rep=i//48;e=expected_ids('development',seed,i)
 if row.get('split')!='development' or row.get('seed')!=seed:errors.append('split_or_seed')
 if row.get('cluster_id')!=f'development-{seed}-{i}':errors.append('cluster_id')
 if row.get('schema_index')!=schema_i or tuple(row.get('schema',()))!=schema:errors.append('schema')
 if row.get('orientation')!=('reverse' if reverse else 'forward'):errors.append('orientation')
 if row.get('entities')!=e or len(set(row.get('entities',[])))!=16:errors.append('entity_ids')
 lineages=contract['template_lineages']['development'];start=lineages[0];nlin=len(lineages);p1,p2,head=schema
 rule=row.get('rule',{});expected_rule=start+((rep+schema_i+ori)%nlin)
 if (rule.get('body1'),rule.get('body2'),rule.get('head'))!=schema:errors.append('rule_schema')
 if rule.get('template_id')!=expected_rule or rule.get('text')!=manifest['rule_templates'][expected_rule].format(p1=p1,p2=p2,p3=head):errors.append('rule_template_or_render')
 facts=row.get('facts',[]);specs=expected_specs(schema,reverse,e)
 if len(facts)!=8:errors.append('fact_count')
 actual={(f.get('relation'),f.get('source'),f.get('target'),f.get('role')) for f in facts}
 if actual!=specs:errors.append('graph_specs')
 occurrences=Counter();fact_ids=set()
 for f in facts:
  r=f.get('relation');src=f.get('source','');dst=f.get('target','');text=f.get('text','');occ=f.get('template_occurrence_index')
  if r not in REL:errors.append('fact_relation');continue
  if src not in e or dst not in e or src==dst or text.count(src)!=1 or text.count(dst)!=1:errors.append('fact_entities')
  elif (text.find(src)<text.find(dst))!=f.get('source_first'):errors.append('fact_direction_label')
  if not isinstance(occ,int) or occ<0:errors.append('fact_occurrence');continue
  ti=start+((rep+REL.index(r)+occ)%nlin)
  if f.get('template_id')!=ti or not start<=ti<start+nlin or text!=manifest['fact_templates'][r][ti].format(a=src,b=dst):errors.append('fact_template_or_render')
  occurrences[r]+=1
  if not isinstance(f.get('fact_id'),str) or not f.get('fact_id'):errors.append('fact_id')
 for r in REL:
  if sorted(f.get('template_occurrence_index') for f in facts if f.get('relation')==r)!=list(range(occurrences[r])):errors.append('occurrence_indices')
 if len({f.get('fact_id') for f in facts})!=len(facts):errors.append('duplicate_fact_ids_in_row')
 edges=[(f['relation'],f['source'],f['target']) for f in facts];derived=nested_closure(edges,schema)
 true_src=e[2] if reverse else e[0];true_dst=e[0] if reverse else e[2];unknown=e[15]
 if (head,true_src,true_dst) not in derived or (head,true_src,unknown) in derived:errors.append('witness_closure')
 base=start+((rep+3*schema_i+ori)%nlin);seen=set();qids=set()
 if len(row.get('queries',[]))!=2:errors.append('query_count')
 for q in row.get('queries',[]):
  ans=q.get('answer')
  if ans=='TRUE':expected=(head,true_src,true_dst);ti=base;depth=1
  elif ans=='UNKNOWN':expected=(head,true_src,unknown);ti=start+((base-start+1)%nlin);depth=0
  else:errors.append('query_answer_class');continue
  seen.add(ans)
  if (q.get('predicate'),q.get('source'),q.get('target'))!=expected:errors.append('query_arguments')
  if q.get('proof_depth')!=depth:errors.append('query_depth')
  if q.get('template_id')!=ti or q.get('text')!=manifest['query_templates'][ti].format(p=expected[0],a=expected[1],b=expected[2]):errors.append('query_template_or_render')
  if ((q.get('predicate'),q.get('source'),q.get('target')) in derived)!=(ans=='TRUE'):errors.append('independent_oracle_label')
  if not isinstance(q.get('query_id'),str) or not q.get('query_id'):errors.append('query_id')
  qids.add(q.get('query_id'))
 if seen!={'TRUE','UNKNOWN'}:errors.append('paired_query_answers')
 if len(qids)!=len(row.get('queries',[])):errors.append('duplicate_query_ids_in_row')
 return errors
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--development',type=Path,required=True);ap.add_argument('--fit-gzip',type=Path,required=True);ap.add_argument('--report',type=Path,required=True);a=ap.parse_args()
 rows=read_jsonl(a.development);fit=read_jsonl(a.fit_gzip);manifest=json.loads(MANIFEST.read_text());errors=Counter();cells=Counter();ids={'cluster':set(),'entity':set(),'fact':set(),'query':set()};fit_entities={e for r in fit for e in r.get('entities',[])}
 for row in rows:
  for issue in audit_row(row,manifest):errors[issue]+=1
  cells[(row.get('schema_index'),row.get('orientation'))]+=1
  if row.get('cluster_id') in ids['cluster']:errors['duplicate_cluster_id']+=1
  ids['cluster'].add(row.get('cluster_id'))
  for field,key in [('entities','entity'),('facts','fact'),('queries','query')]:
   for item in row.get(field,[]):
    value=item if field=='entities' else item.get({'facts':'fact_id','queries':'query_id'}[field])
    if value in ids[key]:errors[f'duplicate_global_{key}_id']+=1
    ids[key].add(value)
  if any(e in fit_entities for e in row.get('entities',[])):errors['fit_dev_entity_overlap']+=1
 expected={(i,o) for i in range(24) for o in ('forward','reverse')}
 fit_lineages=set(range(8));dev_lineages=set(range(8,12));actual_dev_templates=set()
 for row in rows:
  actual_dev_templates.add(row.get('rule',{}).get('template_id'))
  actual_dev_templates.update(f.get('template_id') for f in row.get('facts',[]))
  actual_dev_templates.update(q.get('template_id') for q in row.get('queries',[]))
 if not actual_dev_templates.issubset(dev_lineages):errors['development_template_lineage_leak']+=1
 if actual_dev_templates & fit_lineages:errors['fit_dev_template_lineage_overlap']+=1
 if len(rows)!=COUNT:errors['row_count']+=1
 if set(cells)!=expected or any(v!=100 for v in cells.values()):errors['schema_orientation_balance']+=1
 report={'status':'PASS_DEVELOPMENT_DATA_AUDIT' if not errors else 'FAIL_DEVELOPMENT_DATA_AUDIT','rows':len(rows),'cells':len(cells),'cell_min':min(cells.values()) if cells else 0,'cell_max':max(cells.values()) if cells else 0,'unique_cluster_ids':len(ids['cluster']),'unique_entity_ids':len(ids['entity']),'unique_fact_ids':len(ids['fact']),'unique_query_ids':len(ids['query']),'fit_dev_entity_overlap':bool(errors.get('fit_dev_entity_overlap')),'fit_dev_template_lineage_overlap':bool(errors.get('fit_dev_template_lineage_overlap')),'development_template_lineages':sorted(actual_dev_templates),'errors':dict(errors),'development_sha256':sha(a.development),'fit_gzip_sha256':sha(a.fit_gzip),'manifest_sha256':sha(MANIFEST)}
 output=a.report if a.report.is_absolute() else ROOT/a.report;output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2,sort_keys=True))
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
