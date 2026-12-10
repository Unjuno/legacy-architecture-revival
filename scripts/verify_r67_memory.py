#!/usr/bin/env python3
"""Coverage and artifact-hash audit for R67 isolated RSS workers."""
import argparse,hashlib,json
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--measurements',required=True);p.add_argument('--confirmation-audit',required=True);p.add_argument('--eligible-programs',nargs='+',type=int,required=True);p.add_argument('--report',required=True);a=p.parse_args();rows=[json.loads(x) for x in Path(a.measurements).read_text().splitlines() if x];audit=json.loads(Path(a.confirmation_audit).read_text());errs=[];seen=set()
 for x in rows:
  k=(x['program_seed'],x['route'],x['seed'])
  if k in seen:errs.append(f'duplicate:{k}')
  seen.add(k)
  if x.get('study_id')!='R67' or x.get('program_seed') not in a.eligible_programs or x.get('route') not in ('teacher','student') or x.get('seed') not in (41,53,67) or x.get('clusters')!=4800 or x.get('queries')!=38400 or x.get('peak_rss_kib',0)<=0 or not x.get('artifact_loading_included') or x.get('data_sha256')!=audit.get('data_hashes',{}).get(str(x.get('program_seed')),{}).get('confirmation'):errs.append(f'invalid:{k}')
 expected={(ps,route,seed) for ps in a.eligible_programs for route in ('teacher','student') for seed in (41,53,67)}
 if seen!=expected:errs.append('coverage')
 out={'study_id':'R67','status':'PASS' if not errs else 'FAIL','errors':len(errs),'first_errors':errs[:100],'measurements':len(rows),'measurements_sha256':sha(a.measurements),'eligible_programs':sorted(a.eligible_programs)};rp=Path(a.report)
 if rp.exists():raise FileExistsError(rp)
 rp.parent.mkdir(parents=True,exist_ok=True);rp.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
