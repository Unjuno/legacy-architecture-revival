#!/usr/bin/env python3
"""Independent input, derivation, operation-count, and archive verifier."""
import argparse,hashlib,itertools,json,random
from collections import defaultdict
from pathlib import Path
SEEDS=(101,211,307,401,503);MS=(2,3,4);KS=(1,2,3,4,5);STRATA=('sparse','dense')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def regenerate(seed,m,k,stratum):
 rng=random.Random(seed*100003+m*101+k*7+(0 if stratum=='sparse' else 1));tables=[]
 for i in range(m):
  rows=[]
  for j in range(k):
   if stratum=='sparse':
    if j==0:left='root0' if i==0 else f'join{i}';right='leaf0' if i==m-1 else f'join{i+1}'
    else:left=f'decoyL:{i}:{j}';right=f'decoyR:{i}:{j}'
   else:
    left=f'root:{j}' if i==0 else f'join{i}';right=f'leaf:{j}' if i==m-1 else f'join{i+1}'
   rows.append({'bank_id':f'p{i}.b{j}','values':[left,right,f'tag:{i}:{j}']})
  rng.shuffle(rows);tables.append(rows)
 return {'seed':seed,'m':m,'k':k,'stratum':stratum,'tables':tables,'rule':{'antecedents':[f'P{i}' for i in range(m)],'join_variables':[f'x{i}' for i in range(m+1)],'private_variables':[f'z{i}' for i in range(m)],'consequent':['R','x0',f'x{m}']}}
def oracle_backtrack(t):
 m=t['m'];results=[];checks=0
 def step(i,chosen):
  nonlocal checks
  if i==m:
   results.append({'banks':[r['bank_id'] for r in chosen],'conclusion':[chosen[0]['values'][0],chosen[-1]['values'][1]]});return
  for row in t['tables'][i]:
   if i:
    checks+=1
    if chosen[-1]['values'][1]!=row['values'][0]:continue
   step(i+1,chosen+[row])
 step(0,[])
 return results,checks
def independent_index(t):
 prefixes=[(r['values'][0],r['values'][1],(r['bank_id'],)) for r in t['tables'][0]]
 probes=matches=extensions=0
 for table in t['tables'][1:]:
  by_key=defaultdict(list)
  for record in table:by_key[record['values'][0]].append(record)
  expanded=[]
  for start,last,ids in prefixes:
   probes+=1
   for record in by_key.get(last,[]):
    matches+=1;extensions+=1;expanded.append((start,record['values'][1],ids+(record['bank_id'],)))
  prefixes=expanded
 results=[{'banks':list(ids),'conclusion':[start,last]} for start,last,ids in prefixes]
 return results,{'index_probes':probes,'matching_bucket_rows_visited':matches,'partial_extensions':extensions,'antecedent_index_build_rows':sum(len(x) for x in t['tables'][1:])}
def cartesian_comparison_count_by_prefix(t):
 # At boundary i, each already-compatible prefix is paired with every
 # Cartesian completion of the remaining tables; count those comparisons
 # without enumerating full m-way tuples.
 prefixes=[(r['values'][0],r['values'][1]) for r in t['tables'][0]];checks=0
 for i in range(t['m']-1):
  checks+=len(prefixes)*(t['k']**(t['m']-i-1));expanded=[]
  for start,last in prefixes:
   for row in t['tables'][i+1]:
    if last==row['values'][0]:expanded.append((start,row['values'][1]))
  prefixes=expanded
 return checks
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,required=True);ap.add_argument('--output',default='verification.json');a=ap.parse_args();root=a.run
 theories=json.loads((root/'theories.json').read_text());expected=[regenerate(s,m,k,z) for s in SEEDS for m in MS for k in KS for z in STRATA]
 fail=[]
 if theories!=expected:fail.append(('input_regeneration_mismatch',))
 cells=[json.loads(x) for x in (root/'cell_results.jsonl').read_text().splitlines()];summary=json.loads((root/'summary.json').read_text())
 if len(cells)!=150 or summary.get('cells')!=150:fail.append(('cell_count_mismatch',len(cells),summary.get('cells')))
 sparse_pass=dense_pass=0
 for t,row in zip(expected,cells):
  cart,eq=oracle_backtrack(t);ind,ic=independent_index(t);independent_eq=cartesian_comparison_count_by_prefix(t);key=(t['seed'],t['m'],t['k'],t['stratum'])
  if (row['seed'],row['m'],row['k'],row['stratum'])!=key:fail.append(('cell_order_mismatch',key))
  if row['cartesian_matches']!=cart or row['indexed_matches']!=ind or cart!=ind:fail.append(('derivation_mismatch',key))
  # `eq` belongs to the recursive set-comparison oracle; that oracle visits
  # only compatible prefixes, so it is intentionally not the scanner counter.
  if row['cartesian_counts']!={'cartesian_tuples_visited':t['k']**t['m'],'boundary_equality_checks':independent_eq}:fail.append(('cartesian_counter_mismatch',key))
  if row['indexed_counts']!=ic:fail.append(('index_counter_mismatch',key))
  if row['match_count']!=len(cart) or row['unique_conclusions']!=len({tuple(x['conclusion']) for x in cart}):fail.append(('summary_cell_mismatch',key))
  if t['stratum']=='sparse' and t['m']>=2 and t['k']>=3:
   sparse_pass+=int(ic['partial_extensions']<t['k']**t['m'])
  if t['stratum']=='dense':dense_pass+=int(len(cart)==t['k']**t['m'] and len(ind)==t['k']**t['m'])
 hashes={}
 for line in (root/'SHA256SUMS').read_text().splitlines():
  h,name=line.split('  ',1);hashes[name]=sha(root/name)==h
 if len(hashes)!=4 or not all(hashes.values()):fail.append(('checksum_mismatch',hashes))
 sparse_total=len(SEEDS)*len(MS)*3;dense_total=len(SEEDS)*len(MS)*len(KS)
 operation='JOIN_OPERATION_PASS' if sparse_pass==sparse_total and dense_pass==dense_total else 'JOIN_OPERATION_FAIL'
 result={'status':'MATCH_AUDIT_PASS' if not fail else 'MATCH_AUDIT_FAIL','operation_gate':operation,'sparse_cells_passed':sparse_pass,'sparse_cells_registered':sparse_total,'dense_cells_passed':dense_pass,'dense_cells_registered':dense_total,'verified_cells':len(cells),'checksums':hashes,'failure_count':len(fail),'first_failures':fail[:20]}
 (root/a.output).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));raise SystemExit(bool(fail))
if __name__=='__main__':main()
