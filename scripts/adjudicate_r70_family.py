#!/usr/bin/env python3
"""Require all nine program×seed confirmation cells for each per-Q H2/H3 family pass."""
import argparse,hashlib,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--query-count',type=int,choices=[128,256],required=True);p.add_argument('--reports',nargs=3,required=True,help='One corrected per-program adjudication report for each of the three program seeds; each contains all three model seeds');p.add_argument('--output',required=True);a=p.parse_args();rows=[json.loads(Path(x).read_text()) for x in a.reports];expected={(p,s) for p in (6803,6827,6841) for s in ('41','53','67')};seen=set();errors=[];cells={'H2':[],'H3':[]}
 for r in rows:
  if r.get('study_id')!='R70' or r.get('query_count')!=a.query_count or r.get('status')!='PASS': errors.append('identity_or_cell_integrity')
  prog=int(r['program_seed'])
  for seed,v in r.get('per_seed',{}).items():
   key=(prog,seed)
   if key in seen: errors.append(f'duplicate:{key}')
   seen.add(key)
   for h in ('H2','H3'):
    cells[h].append({'program_seed':prog,'model_seed':seed,'status':v[h]['status']})
 if seen!=expected: errors.append('cell_coverage')
 out={'study_id':'R70','query_count':a.query_count,'status':'PASS' if not errors else 'FAIL','H2':'PASS' if not errors and all(x['status']=='PASS' for x in cells['H2']) else 'FAIL','H3':'PASS' if not errors and all(x['status']=='PASS' for x in cells['H3']) else 'FAIL','errors':errors,'cells':cells,'report_sha256':{str(Path(x)):hashlib.sha256(Path(x).read_bytes()).hexdigest() for x in a.reports}};dest=Path(a.output)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R70','Q':a.query_count,'H2':out['H2'],'H3':out['H3'],'errors':len(errors)},sort_keys=True))
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
