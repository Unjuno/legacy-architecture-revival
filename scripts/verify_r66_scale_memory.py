#!/usr/bin/env python3
"""Check complete isolated-worker RSS coverage for R66's maximum size."""
import argparse,hashlib,json
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--measurements',required=True);p.add_argument('--profiler',default='scripts/profile_r66_scale_memory.py');p.add_argument('--report',required=True);a=p.parse_args();rows=[json.loads(x) for x in Path(a.measurements).read_text().splitlines() if x];errs=[];seen=set()
 for x in rows:
  k=(x.get('route'),int(x.get('seed',-1)))
  if k in seen:errs.append('duplicate:'+str(k))
  seen.add(k)
  if x.get('study_id')!='R66' or x.get('route') not in ('teacher','student') or x.get('seed') not in (41,53,67) or x.get('entity_count')!=1024 or x.get('clusters')!=100 or x.get('queries')!=800 or int(x.get('peak_rss_kib',0))<=0 or not x.get('artifact_loading_included'):errs.append('invalid_measurement:'+str(k))
 expected={(r,s) for r in ('teacher','student') for s in (41,53,67)}
 if seen!=expected:errs.append('coverage')
 out={'study_id':'R66','status':'PASS' if not errs else 'FAIL','errors':len(errs),'first_errors':errs[:50],'measurements':len(rows),'profiler_sha256':sha(a.profiler),'measurements_sha256':sha(a.measurements)};Path(a.report).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
