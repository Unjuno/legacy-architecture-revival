#!/usr/bin/env python3
"""Independent structural verifier for R61 generated relation datasets."""
import argparse, collections, hashlib, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LABELS=('parent_of','part_of','located_in','works_for')
SPECS={'train':(6000,set(range(6))),'development':(600,set((6,7))),'confirmation':(2000,set(range(8,12)))}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path):return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
def reachable(items, sequence, source, target):
 current={source}
 for relation in sequence:
  nxt=set()
  for item in items:
   if item['relation']==relation and item['head'] in current:nxt.add(item['tail'])
  current=nxt
 return target in current
def inspect_split(name, data, templates, global_names, story_ids):
 expected, allowed=SPECS[name];
 if len(data)!=expected:raise ValueError(f'{name} row count mismatch')
 counts=collections.Counter();tids=set(); queries=0
 for row in data:
  sid=row.get('story_id')
  if not sid or sid in story_ids:raise ValueError('duplicate or missing story id')
  story_ids.add(sid);facts=row.get('facts');qs=row.get('queries')
  if not 4<=len(facts)<=8 or len(qs)!=2:raise ValueError('fact/query count')
  seenfact=set();local_names=set()
  for f in facts:
   rel=f.get('relation');tid=f.get('template_id')
   if rel not in LABELS or tid not in allowed:raise ValueError('relation/template scope')
   if f.get('fact_id') in seenfact:raise ValueError('duplicate fact id')
   seenfact.add(f['fact_id']);counts[rel]+=1;tids.add(tid)
   if f.get('text')!=templates[rel][tid].format(head=f['head'],tail=f['tail']):raise ValueError('render mismatch')
   local_names.update((f['head'],f['tail']))
  if global_names & local_names:raise ValueError('entity name crosses stories')
  global_names.update(local_names)
  by={q.get('query_id'):q for q in qs}
  if len(by)!=2 or sorted(q['answer'] for q in qs)!=[False,True]:raise ValueError('query balance')
  if any(q['query_id'].endswith('-qpos')!=q['answer'] for q in qs):raise ValueError('query identity/label')
  for q in qs:
   if q['start'] not in local_names:raise ValueError('query source absent from graph')
   if q['answer'] and q['target'] not in local_names:raise ValueError('positive target absent from graph')
   if not q['answer']:
    if q['target'] in local_names or q['target'] in global_names:raise ValueError('negative target is not fresh')
    global_names.add(q['target'])
   actual=reachable(facts,q['relations'],q['start'],q['target'])
   if actual is not q['answer']:raise ValueError('answer/path mismatch')
   if len(q['relations']) not in (2,3,4) or any(r not in LABELS for r in q['relations']):raise ValueError('query relation sequence')
   queries+=1
 # Generating with random relation assignment should remain near-uniform; frozen margin is 3 pp.
 total=sum(counts.values()); shares={k:counts[k]/total for k in LABELS}
 if max(abs(x-.25) for x in shares.values())>.03:raise ValueError('relation balance exceeds 3 pp')
 return {'stories':len(data),'facts':total,'queries':queries,'relation_counts':dict(counts),'relation_share':shares,'template_ids_used':sorted(tids)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input-dir',type=Path,required=True);ap.add_argument('--stage',choices=('development','confirmation'),required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 tdoc=json.loads((ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json').read_text());tpl=tdoc['templates'];global_names=set();story_ids=set();result={}
 names=['train','development']+(['confirmation'] if a.stage=='confirmation' else [])
 for name in names:result[name]=inspect_split(name,rows(a.input_dir/f'{name}.jsonl'),tpl,global_names,story_ids)
 manifest=a.input_dir/'data_manifest.json';m=json.loads(manifest.read_text())
 for name in names:
  p=a.input_dir/f'{name}.jsonl'
  key='development' if name=='development' else name
  rec=m['splits'].get(p.name,m.get('confirmation',{}))
  if rec.get('sha256')!=sha(p):raise ValueError(f'{name} data checksum mismatch')
 out={'status':'PASS_R61_DATA_AUDIT','stage':a.stage,'template_sha256':sha(ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json'),'generator_sha256':sha(ROOT/'experiments/r61_faustus_transfer/generate_data.py'),'data_manifest_sha256':sha(manifest),'splits':result,'confirmation_accessed':a.stage=='confirmation','raw_text_retained_in_audit':False,'python':sys.version.split()[0]}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
