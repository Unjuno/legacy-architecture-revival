#!/usr/bin/env python3
"""Frozen train-only Cypher AST round-trip mechanics screen."""
from __future__ import annotations
import argparse,csv,hashlib,json,pathlib,subprocess,sys,platform,os,io
from collections import Counter
from cypher_ast import parse,render
EXPECTED_SHA256='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d'
EXPECTED_BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
FIELDS=['id','nl','mr','nl_gold_linked','nl_bracketed','entities','num_nodes','template_id','type','return_count']
FIXTURES=[
 'MATCH (x0:Person WHERE x0.name = "Alice")-[:KNOWS]-(x1:Person)\nMATCH (x1:Person)-[:HAS_PHONE]-(x2:Phone WHERE x2.phoneNo = "555")\nRETURN COUNT(DISTINCT x0)',
 'MATCH (x0:Officer WHERE x0.name = "O\\\"Neil" AND x0.rank = "Inspector")-[:INVESTIGATED_BY]-(x1:Crime)\nRETURN x0.name',
 'MATCH (x0:Crime)-[:OCCURRED_AT]-(x1:Location WHERE x1.address = "Main St")\nRETURN x0.date\nORDER BY x0.date DESC\nLIMIT 1',
]
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--input',required=True,type=pathlib.Path); ap.add_argument('--run',required=True,type=pathlib.Path); ap.add_argument('--registered-commit',required=True); a=ap.parse_args()
 repo=pathlib.Path(__file__).resolve().parents[2]
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
 if head!=a.registered_commit: raise SystemExit(f'COMMIT_MISMATCH {head}')
 if subprocess.check_output(['git','status','--porcelain'],cwd=repo,text=True).strip(): raise SystemExit('DIRTY_CHECKOUT')
 if a.run.exists() and any(a.run.iterdir()): raise SystemExit('REFUSE_NONEMPTY_OUTPUT')
 raw=a.input.read_bytes(); source_sha=sha(raw); blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 if source_sha!=EXPECTED_SHA256 or blob!=EXPECTED_BLOB: raise SystemExit('SOURCE_DIGEST_MISMATCH')
 rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
 if len(rows)!=2905 or list(rows[0])!=FIELDS: raise SystemExit('SOURCE_SCHEMA_OR_ROW_COUNT_MISMATCH')
 fixture_summary=[]
 for i,q in enumerate(FIXTURES):
  ast=parse(q); out=render(ast); back=parse(out)
  if ast!=back: raise SystemExit(f'FIXTURE_ROUNDTRIP_FAIL_{i}')
  fixture_summary.append({'id':i,'query_sha256':sha(q.encode()),'canonical_sha256':sha(out.encode()),'ast_sha256':sha(json.dumps(ast,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()),'match_clauses':len(ast['matches']),'nodes':len({n['var'] for p in ast['matches'] for n in p['nodes']})})
 a.run.mkdir(parents=True,exist_ok=True); details=[]; errors=[]
 for r in rows:
  try:
   ast=parse(r['mr']); canon=render(ast); back=parse(canon)
   if ast!=back: raise ValueError('ROUNDTRIP_AST_MISMATCH')
   nodes={n['var'] for p in ast['matches'] for n in p['nodes']}
   edges=sum(len(p['rels']) for p in ast['matches'])
   if len(nodes)!=int(r['num_nodes']): raise ValueError('UNIQUE_NODE_COUNT_MISMATCH')
   details.append({'id':r['id'],'query_sha256':sha(r['mr'].encode()),'ast_sha256':sha(json.dumps(ast,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()),'canonical_sha256':sha(canon.encode()),'reported_nodes':int(r['num_nodes']),'unique_nodes':len(nodes),'match_clauses':len(ast['matches']),'relationship_occurrences':edges,'filter_count':sum(len(n['where']) for p in ast['matches'] for n in p['nodes']),'return_kind':ast['return']['kind'],'has_order':ast['order'] is not None,'limit':ast['limit']})
  except Exception as e: errors.append({'id':r.get('id'),'error':type(e).__name__,'reason':str(e)})
 details_path=a.run/'rows.jsonl'; details_path.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in details))
 counts={
 'rows':len(rows),'parsed':len(details),'errors':len(errors),
 'node_count':dict(sorted(Counter(str(x['unique_nodes']) for x in details).items(),key=lambda z:int(z[0]))),
 'match_clauses':dict(sorted(Counter(str(x['match_clauses']) for x in details).items(),key=lambda z:int(z[0]))),
 'edge_occurrences':dict(sorted(Counter(str(x['relationship_occurrences']) for x in details).items(),key=lambda z:int(z[0]))),
 'return_kinds':dict(sorted(Counter(x['return_kind'] for x in details).items())),
 'ordered':sum(x['has_order'] for x in details),'limits':dict(sorted(Counter(str(x['limit']) for x in details if x['limit'] is not None).items())),
 'all_unique_node_counts_match':not errors,
 }
 status='PASS_MECHANICS_TRAIN_GRAMMAR' if len(details)==2905 and not errors else 'FAIL_MECHANICS_TRAIN_GRAMMAR'
 manifest={'status':status,'registered_commit':head,'source_repository':'interact-erc/ZOGRASCOPE','source_commit':'b2f91718b1324fdf8c759131d0d7c47c0eb33373','source_path':'data/zograscope_train_v1.csv','source_bytes':len(raw),'source_sha256':source_sha,'source_git_blob':blob,'test_members_accessed':False,'pole_graph_accessed':False,'raw_examples_archived':False,'runner_sha256':sha(pathlib.Path(__file__).read_bytes()),'parser_sha256':sha(pathlib.Path(__file__).with_name('cypher_ast.py').read_bytes()),'protocol_sha256':sha((repo/'research/R27_WFST_TRAIN_MECHANICS_PLAN.md').read_bytes()),'environment':{'python':sys.version.split()[0],'platform':platform.platform(),'cpu_model':next((line.split(':',1)[1].strip() for line in pathlib.Path('/proc/cpuinfo').read_text(errors='ignore').splitlines() if line.startswith('model name')), 'UNAVAILABLE'),'cpu_count':os.cpu_count(),'threads':1,'energy':'NOT_MEASURED'},'fixture_results':fixture_summary,'summary':counts,'errors':errors}
 (a.run/'run_manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
 print(json.dumps(manifest,indent=2,sort_keys=True))
 if status!='PASS_MECHANICS_TRAIN_GRAMMAR': return 1
 return 0
if __name__=='__main__': raise SystemExit(main())
