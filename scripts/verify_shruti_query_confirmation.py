#!/usr/bin/env python3
"""Independent workload, hash-join oracle, and output audit for confirmation r1."""
import argparse, hashlib, itertools, json, statistics
import random
from collections import defaultdict
from pathlib import Path

SEEDS=(107,211,307,401,503);SIZES=(16,64,256,1024);STRATA=('sparse','dense')
ENTITIES=tuple(f'e{i}' for i in range(128));AVAILABLE=ENTITIES[:126]
CONTROL=(('e0','e1'),('e1','e2'),('e2','e8'))
QUERIES=(('e0','e8'),('e126','e127'))+tuple((x,y) for x in ENTITIES for y in ENTITIES if (x,y) not in {('e0','e8'),('e126','e127')})[:498]

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def independent_join(rel):
 # Materialize the exact relation via two independently constructed hash joins.
 p1=defaultdict(list);p2=defaultdict(list)
 for x,y in rel['P1']:p1[x].append(y)
 for x,y in rel['P2']:p2[x].append(y)
 result=defaultdict(int)
 for source,mid1 in rel['P0']:
  for mid2 in p1.get(mid1,()):
   for target in p2.get(mid2,()):result[(source,target)]+=1
 return result

def regenerate(seed,k,stratum):
 rng=random.Random(seed*100003+k*97+(0 if stratum=='sparse' else 1))
 if stratum=='sparse':
  pools=((AVAILABLE,tuple(f'e{i}' for i in range(1,33))),
         (('e1',)+tuple(f'e{i}' for i in range(33,64)),('e2',)+tuple(f'e{i}' for i in range(64,95))),
         (('e2',)+tuple(f'e{i}' for i in range(95,126)),AVAILABLE))
 else:pools=tuple((AVAILABLE,AVAILABLE) for _ in range(3))
 tables=[]
 for i,(left,right) in enumerate(pools):
  anchor=CONTROL[i];pairs=[(x,y) for x in left for y in right if (x,y)!=anchor]
  if stratum=='dense':pairs=[(x,y) for x in AVAILABLE for y in AVAILABLE if (x,y)!=anchor]
  selected=[anchor]+rng.sample(pairs,k-1);rng.shuffle(selected);tables.append([list(t) for t in selected])
 return {'seed':seed,'k':k,'stratum':stratum,'entities':list(ENTITIES),
         'relations':dict(zip(('P0','P1','P2'),tables)),'queries':[list(q) for q in QUERIES],
         'rule':{'antecedents':['P0(x0,x1)','P1(x1,x2)','P2(x2,x3)'],'consequent':'R(x0,x3)'}}

def worker_reference(rel,queries):
 # Count the candidate lookup categories independently for validation.
 indexes={p:defaultdict(list) for p in ('P0','P1','P2')}
 for p,rows in rel.items():
  for x,y in rows:indexes[p][x].append(y)
 answers=[];probes=visited=extensions=proofs=0
 for source,target in queries:
  probes+=1; mids=indexes['P0'].get(source,());visited+=len(mids);count=0
  for b in mids:
   extensions+=1;probes+=1;cs=indexes['P1'].get(b,());visited+=len(cs)
   for c in cs:
    extensions+=1;probes+=1;ends=indexes['P2'].get(c,());visited+=len(ends)
    for end in ends:
     extensions+=1
     if end==target:count+=1
  proofs+=count;answers.append({'query':[source,target],'answer':count>0,'proof_count':count})
 return answers,{'index_probes':probes,'bucket_rows_visited':visited,'partial_extensions':extensions,'proofs':proofs}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('archive',type=Path);ap.add_argument('--output',default='verification.json');a=ap.parse_args();root=a.archive
 failures=[];manifest={l.split('  ',1)[1]:l.split('  ',1)[0] for l in (root/'SHA256SUMS').read_text().splitlines()}
 for rel,d in manifest.items():
  p=root/rel
  if not p.is_file() or digest(p)!=d:failures.append('checksum:'+rel)
 expected={(s,k,z) for s,k,z in itertools.product(SEEDS,SIZES,STRATA)}
 actual=[json.loads(l) for l in (root/'cells.jsonl').read_text().splitlines()];seen=set();answer_rows=0
 for cell in actual:
  seed,k,stratum=cell['seed'],cell['k'],cell['stratum'];cid=cell['cell_id'];key=(seed,k,stratum);seen.add(key)
  path=root/'inputs'/f'{cid}.json'
  if not path.exists():failures.append(f'missing_input:{cid}');continue
  kb=json.loads(path.read_text());queries=[tuple(q) for q in kb['queries']]
  if kb!=regenerate(seed,k,stratum):failures.append(f'generator_reproduction:{cid}')
  if queries!=list(QUERIES) or len(set(queries))!=500:failures.append(f'queries:{cid}')
  rel={p:[tuple(t) for t in rows] for p,rows in kb['relations'].items()}
  if any(len(rows)!=k or len(set(rows))!=k for rows in rel.values()):failures.append(f'relation_size_or_duplicate:{cid}')
  if any(('e126' in row or 'e127' in row) for rows in rel.values() for row in rows):failures.append(f'reserved_entities:{cid}')
  if any(CONTROL[i] not in rel[f'P{i}'] for i in range(3)):failures.append(f'controlled_path:{cid}')
  if cell['cell_id']!=f's{seed}_k{k}_{stratum}' or len(cell['methods'])!=2:failures.append(f'cell_identity:{cid}')
  exact=independent_join(rel)
  methods={m['method']:m for m in cell['methods']}
  if set(methods)!={'phase_coded','indexed_tuple'}:failures.append(f'method_names:{cid}')
  for name,row in methods.items():
   answer,counts=worker_reference(rel,queries);answer_rows+=len(row['answers'])
   if row['answers']!=answer:failures.append(f'worker_reference:{cid}:{name}')
   if any(x['answer']!=(exact.get(tuple(x['query']),0)>0) or x['proof_count']!=exact.get(tuple(x['query']),0) for x in row['answers']):failures.append(f'oracle_answer:{cid}:{name}')
   if row['operation_counts']!=counts:failures.append(f'operation_count:{cid}:{name}')
   if name=='phase_coded':
    pm=row.get('phase_map')
    if pm!={e:i+1 for i,e in enumerate(kb['entities'])} or len(set(pm.values()))!=128:failures.append(f'phase_identity:{cid}')
   elif row.get('phase_map') is not None:failures.append(f'unexpected_phase_map:{cid}')
   if len(row['timings_seconds'])!=5 or any(t<=0 for t in row['timings_seconds']):failures.append(f'timing_rows:{cid}:{name}')
   if abs(row['median_query_batch_seconds']-statistics.median(row['timings_seconds']))>1e-12:failures.append(f'timing_median:{cid}:{name}')
   if abs(row['complete_path_seconds']-(row['load_seconds']+row['build_seconds']+row['first_query_batch_seconds']))>1e-12:failures.append(f'complete_path:{cid}:{name}')
   if row['cap']!=1024 or row['serialized_input_bytes']!=path.stat().st_size or row['peak_rss_kib']<=0:failures.append(f'resources:{cid}:{name}')
  phase_ans={tuple(x['query']):x['answer'] for x in methods['phase_coded']['answers']}
  if phase_ans.get(('e0','e8')) is not True or phase_ans.get(('e126','e127')) is not False:failures.append(f'query_control_labels:{cid}')
 if seen!=expected:failures.append('cell_coverage')
 expected_manifest={f'inputs/s{s}_k{k}_{z}.json' for s,k,z in expected}|{'cells.jsonl','environment.json','summary.json'}
 if set(manifest)!=expected_manifest:failures.append('manifest_file_set')
 status='QUERY_AUDIT_PASS' if not failures else 'QUERY_AUDIT_FAIL'
 result={'status':status,'cells':len(actual),'worker_rows':sum(len(x['methods']) for x in actual),'saved_answer_rows':answer_rows,'failures':failures}
 (root/a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
 if failures:raise SystemExit(1)
if __name__=='__main__':main()
