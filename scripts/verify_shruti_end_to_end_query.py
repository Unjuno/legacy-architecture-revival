#!/usr/bin/env python3
"""Independent exhaustive correctness and archive verifier for the query screen."""
from __future__ import annotations
import argparse, hashlib, itertools, json, statistics
from collections import defaultdict
from pathlib import Path

SEEDS=(19,31,43,59,73); SIZES=(4,8,16,32,64); STRATA=('sparse','dense'); CAPS=(64,2,4)

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def exhaustive(rel):
 # Independent Cartesian semantic oracle. Distinct derivations are retained only as a count.
 results=defaultdict(int)
 for a,b in rel['P0']:
  for b2,c in rel['P1']:
   if b!=b2:continue
   for c2,d in rel['P2']:
    if c==c2:results[(a,d)]+=1
 return results

def counters_reference(rel,queries):
 # Separately recompute the exact operation categories emitted by either indexed worker.
 indexes={p:defaultdict(list) for p in ('P0','P1','P2')}
 for p,rows in rel.items():
  for a,b in rows:indexes[p][a].append(b)
 probes=visited=extensions=proofs=0; answers=[]
 for source,target in queries:
  probes+=1; middles=indexes['P0'].get(source,[]);visited+=len(middles);count=0
  for mid1 in middles:
   extensions+=1;probes+=1; middles2=indexes['P1'].get(mid1,[]);visited+=len(middles2)
   for mid2 in middles2:
    extensions+=1;probes+=1;ends=indexes['P2'].get(mid2,[]);visited+=len(ends)
    for end in ends:
     extensions+=1
     if end==target:count+=1
  proofs+=count;answers.append({'query':[source,target],'answer':count>0,'proof_count':count})
 return answers,{'index_probes':probes,'bucket_rows_visited':visited,'partial_extensions':extensions,'proofs':proofs}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('archive',type=Path);ap.add_argument('--output',default='verification.json');a=ap.parse_args();root=a.archive
 failures=[]; manifest={line.split('  ',1)[1]:line.split('  ',1)[0] for line in (root/'SHA256SUMS').read_text().splitlines()}
 for rel,dig in manifest.items():
  p=root/rel
  if not p.is_file() or digest(p)!=dig:failures.append('checksum:'+rel)
 raw=[json.loads(l) for l in (root/'cells.jsonl').read_text().splitlines()];seen=set();query_rows=overflow_checks=0
 expected={(s,k,z) for s,k,z in itertools.product(SEEDS,SIZES,STRATA)}
 for cell in raw:
  seed,k,stratum=cell['seed'],cell['k'],cell['stratum'];key=(seed,k,stratum);seen.add(key);cid=cell['cell_id']
  ip=root/'inputs'/f'{cid}.json'
  if not ip.exists():failures.append(f'missing_input:{cid}');continue
  kb=json.loads(ip.read_text()); query=[tuple(q) for q in kb['queries']]
  if len(query)!=100 or len(set(query))!=100:failures.append(f'query_set:{cid}')
  expected_q=[('e0','e8'),('e18','e19')]+[(x,y) for x in kb['entities'] for y in kb['entities'] if (x,y) not in {('e0','e8'),('e18','e19')}][:98]
  if query!=expected_q:failures.append(f'query_set:{cid}')
  rel0={p:[tuple(x) for x in rows] for p,rows in kb['relations'].items()}
  if any(len(rows)!=k or len(set(rows))!=k for rows in rel0.values()):failures.append(f'bank_size_or_duplicates:{cid}')
  if ('e0','e1') not in rel0['P0'] or ('e1','e2') not in rel0['P1'] or ('e2','e8') not in rel0['P2']:failures.append(f'controlled_path:{cid}')
  if any('e18' in row or 'e19' in row for rows in rel0.values() for row in rows):failures.append(f'reserved_entity_used:{cid}')
  full=exhaustive(rel0); methods=cell['methods']
  if len(methods)!=6:failures.append(f'method_rows:{cid}');continue
  for row in methods:
   method=row['method'];cap=row['cap'];query_rows+=len(row['answers'])
   if method=='marker_phase_bank':
    if row.get('phase_map')!={e:i+1 for i,e in enumerate(kb['entities'])} or len(set(row['phase_map'].values()))!=len(kb['entities']):failures.append(f'phase_identity:{cid}:{cap}')
   elif row.get('phase_map') is not None:failures.append(f'baseline_phase_map:{cid}:{cap}')
   rel={p:rs[:cap] for p,rs in rel0.items()};expected_overflow={p:[list(x) for x in rs[cap:]] for p,rs in rel0.items()}
   if row['overflow']!=expected_overflow:failures.append(f'overflow_events:{cid}:{method}:{cap}')
   expected_answers,counts=counters_reference(rel,query)
   oracle_answers=exhaustive(rel)
   if any(r['answer']!=(oracle_answers.get(tuple(r['query']),0)>0) or r['proof_count']!=oracle_answers.get(tuple(r['query']),0) for r in row['answers']):
    failures.append(f'oracle_parity:{cid}:{method}:{cap}')
   if row['answers']!=expected_answers:failures.append(f'answers:{cid}:{method}:{cap}')
   if row['operation_counts']!=counts:failures.append(f'operation_counts:{cid}:{method}:{cap}')
   if len(row['timings_seconds'])!=5 or any(t<=0 for t in row['timings_seconds']):failures.append(f'timings:{cid}:{method}:{cap}')
   if abs(row['median_query_batch_seconds']-statistics.median(row['timings_seconds']))>1e-12:failures.append(f'timing_median:{cid}:{method}:{cap}')
   if row['peak_rss_kib']<=0 or row['serialized_input_bytes']!=ip.stat().st_size:failures.append(f'resource_metadata:{cid}:{method}:{cap}')
  # Verify every full-to-bounded lost query is caused by an ignored tuple on every proof.
  full_rows=[r for r in methods if r['method']=='marker_phase_bank' and r['cap']==64]
  if not full_rows:failures.append(f'full_marker_missing:{cid}');continue
  base=full_rows[0]
  for cap in (2,4):
   bounded=next((r for r in methods if r['method']=='marker_phase_bank' and r['cap']==cap),None)
   if bounded is None:failures.append(f'bounded_marker_missing:{cid}:{cap}');continue
   ignored={p:{tuple(x) for x in rs[cap:]} for p,rs in rel0.items()}
   b_answers={tuple(r['query']):r['answer'] for r in bounded['answers']}
   for q in query:
    if full.get(q,0)>0 and not b_answers.get(q,False):
     all_witnesses=[]
     for x,y in rel0['P0']:
      for y2,z in rel0['P1']:
       if y!=y2:continue
       for z2,w in rel0['P2']:
        if z==z2 and (x,w)==q:all_witnesses.append((('P0',(x,y)),('P1',(y2,z)),('P2',(z2,w))))
     if not all_witnesses or any(not any(tup in ignored[p] for p,tup in witness) for witness in all_witnesses):
      failures.append(f'unexplained_overflow_loss:{cid}:{cap}:{q}')
     else:overflow_checks+=1
 if seen!=expected:failures.append('coverage_cells')
 if set(manifest)!={str(p.relative_to(root)) for p in (root/'inputs').glob('*.json')}|{'cells.jsonl','environment.json','summary.json'}:failures.append('manifest_file_set')
 status='QUERY_AUDIT_PASS' if not failures else 'QUERY_AUDIT_FAIL'
 result={'status':status,'cells':len(raw),'method_cell_records':sum(len(c['methods']) for c in raw),'query_output_rows':query_rows,'bounded_overflow_losses_with_all_witnesses_checked':overflow_checks,'failures':failures}
 (root/a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
 if failures:raise SystemExit(1)
if __name__=='__main__':main()
