#!/usr/bin/env python3
"""Train-only label-space and query-group profile for R27."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,pathlib,sys
from collections import Counter,defaultdict
EXPECTED_SHA='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d'
EXPECTED_BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
FIELDS=['id','nl','mr','nl_gold_linked','nl_bracketed','entities','num_nodes','template_id','type','return_count']
SENTINEL='<R27_VALUE_SLOT>'
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--input',required=True,type=pathlib.Path); ap.add_argument('--output',required=True,type=pathlib.Path); a=ap.parse_args()
 raw=a.input.read_bytes(); blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 if sha(raw)!=EXPECTED_SHA or blob!=EXPECTED_BLOB: raise SystemExit('SOURCE_DIGEST_MISMATCH')
 rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
 if len(rows)!=2905 or list(rows[0])!=FIELDS: raise SystemExit('SOURCE_SCHEMA_MISMATCH')
 sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'experiments/r27_zograscope'))
 from cypher_ast import parse
 sk_mr=defaultdict(set); sk_templates=defaultdict(set); t_sk=defaultdict(set); class_rows=Counter(); nl_counts=Counter(); nl_skeletons=defaultdict(set); nl_queries=defaultdict(set)
 for r in rows:
  ast=parse(r['mr'])
  for match in ast['matches']:
   for node in match['nodes']:
    for cond in node['where']: cond[1]=SENTINEL
  skeleton=sha(json.dumps(ast,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())
  query_hash=sha(r['mr'].encode()); nl_hash=sha(r['nl'].encode())
  sk_mr[skeleton].add(query_hash); sk_templates[skeleton].add(r['template_id']); t_sk[r['template_id']].add(skeleton); class_rows[skeleton]+=1
  nl_counts[nl_hash]+=1; nl_skeletons[nl_hash].add(skeleton); nl_queries[nl_hash].add(query_hash)
 support=Counter(class_rows.values()); exact_group_counts=Counter(len(v) for v in sk_mr.values()); eligible=[k for k,v in sk_mr.items() if len(v)>=2]
 summary={'rows':len(rows),'output_skeleton_classes':len(class_rows),'rows_by_class_support':dict(sorted(support.items())),'class_count_by_distinct_exact_query_groups':dict(sorted(exact_group_counts.items())),'classes_with_two_or_more_query_groups':len(eligible),'rows_covered_by_groupable_classes':sum(class_rows[k] for k in eligible),'rows_excluded_from_grouped_holdout_if_requiring_seen_class':sum(class_rows[k] for k in class_rows if len(sk_mr[k])==1),'official_template_ids_mapping_to_multiple_schema_preserving_skeletons':sum(len(v)>1 for v in t_sk.values()),'skeletons_mapping_to_multiple_official_template_ids':sum(len(v)>1 for v in sk_templates.values()),'duplicate_nl_groups':sum(n>1 for n in nl_counts.values()),'duplicate_nl_groups_cross_skeleton':sum(1 for h,n in nl_counts.items() if n>1 and len(nl_skeletons[h])>1),'duplicate_nl_groups_cross_query_values':sum(1 for h,n in nl_counts.items() if n>1 and len(nl_queries[h])>1),'all_skeletons_map_to_one_official_template_id':all(len(v)==1 for v in sk_templates.values())}
 out={'status':'TRAIN_ONLY_LABEL_SPACE_PROFILE','source':{'repo':'interact-erc/ZOGRASCOPE','commit':'b2f91718b1324fdf8c759131d0d7c47c0eb33373','path':'data/zograscope_train_v1.csv','sha256':sha(raw),'git_blob':blob,'bytes':len(raw)},'access_boundary':{'rows_read':len(rows),'validation_accessed':False,'iid_test_accessed':False,'compositional_test_accessed':False,'length_test_accessed':False,'graph_dump_accessed':False,'raw_nl_or_mr_archived':False},'summary':summary}
 a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n'); print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__': main()
