#!/usr/bin/env python3
"""Independent regex-based verifier for the R27 target-label profile."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,pathlib,re
from collections import Counter,defaultdict
SHA='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d'
BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
def h(b): return hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--input',required=True,type=pathlib.Path); ap.add_argument('--profile',required=True,type=pathlib.Path); ap.add_argument('--output',required=True,type=pathlib.Path); z=ap.parse_args()
 raw=z.input.read_bytes(); errors=[]
 if h(raw)!=SHA or hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=BLOB: errors.append('source_hash')
 rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
 if len(rows)!=2905: errors.append('row_count')
 # This independently uses raw Cypher text and regex literal substitution, not the AST parser.
 value=re.compile(r'"(?:[^"\\]|\\.)*"')
 sk_rows=Counter(); sk_queries=defaultdict(set); sk_templates=defaultdict(set); template_sks=defaultdict(set); nl_counts=Counter(); nl_sks=defaultdict(set); nl_qs=defaultdict(set)
 for r in rows:
  sk=h(value.sub('"<R27_VALUE_SLOT>"',r['mr']).encode())
  q=h(r['mr'].encode()); n=h(r['nl'].encode())
  sk_rows[sk]+=1; sk_queries[sk].add(q); sk_templates[sk].add(r['template_id']); template_sks[r['template_id']].add(sk)
  nl_counts[n]+=1; nl_sks[n].add(sk); nl_qs[n].add(q)
 group_hist=Counter(len(x) for x in sk_queries.values()); eligible=[s for s,q in sk_queries.items() if len(q)>=2]
 expected={'rows':len(rows),'output_skeleton_classes':len(sk_rows),'rows_by_class_support':{str(k):v for k,v in sorted(Counter(sk_rows.values()).items())},'class_count_by_distinct_exact_query_groups':{str(k):v for k,v in sorted(group_hist.items())},'classes_with_two_or_more_query_groups':len(eligible),'rows_covered_by_groupable_classes':sum(sk_rows[s] for s in eligible),'rows_excluded_from_grouped_holdout_if_requiring_seen_class':sum(sk_rows[s] for s in sk_queries if len(sk_queries[s])==1),'official_template_ids_mapping_to_multiple_schema_preserving_skeletons':sum(len(v)>1 for v in template_sks.values()),'skeletons_mapping_to_multiple_official_template_ids':sum(len(v)>1 for v in sk_templates.values()),'duplicate_nl_groups':sum(n>1 for n in nl_counts.values()),'duplicate_nl_groups_cross_skeleton':sum(1 for n,c in nl_counts.items() if c>1 and len(nl_sks[n])>1),'duplicate_nl_groups_cross_query_values':sum(1 for n,c in nl_counts.items() if c>1 and len(nl_qs[n])>1),'all_skeletons_map_to_one_official_template_id':all(len(v)==1 for v in sk_templates.values())}
 p=json.loads(z.profile.read_text())
 if p.get('summary')!=expected: errors.append('profile_summary_mismatch')
 if p.get('source',{}).get('sha256')!=h(raw): errors.append('profile_source_mismatch')
 if p.get('access_boundary',{}).get('raw_nl_or_mr_archived') is not False: errors.append('raw_text_boundary')
 report={'audit':'PASS' if not errors else 'FAIL','errors':errors,'independent_summary':expected,'profile_summary_matches':not errors,'test_or_graph_accessed':False}
 z.output.parent.mkdir(parents=True,exist_ok=True); z.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n'); print(json.dumps(report,indent=2,sort_keys=True)); return 0 if not errors else 1
if __name__=='__main__': raise SystemExit(main())
