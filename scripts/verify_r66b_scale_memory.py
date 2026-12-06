#!/usr/bin/env python3
"""Check complete isolated-worker RSS coverage for R66b's maximum size."""
import argparse,hashlib,json
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--measurements',required=True);p.add_argument('--config',default='experiments/r65_neural_to_rule/r66b_scale_config.json');p.add_argument('--profiler',default='scripts/profile_r66b_scale_memory.py');p.add_argument('--report',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());rows=[json.loads(x) for x in Path(a.measurements).read_text().splitlines() if x];errs=[];seen=set()
 for x in rows:
  k=(x.get('route'),int(x.get('seed',-1)))
  if k in seen:errs.append('duplicate:'+str(k))
  seen.add(k)
  expected_hash=cfg['teacher_checkpoint_sha256'][str(k[1])] if k[0]=='teacher' and k[1] in cfg['teacher_seeds'] else cfg['extracted_rules_sha256'] if k[0]=='student' else None
  if x.get('study_id')!='R66b' or x.get('route') not in ('teacher','student') or x.get('seed') not in (41,53,67) or x.get('entity_count')!=1024 or x.get('clusters')!=100 or x.get('queries')!=800 or int(x.get('peak_rss_kib',0))<=0 or not x.get('artifact_loading_included') or x.get('artifact_sha256')!=expected_hash:errs.append('invalid_measurement:'+str(k))
 expected={(r,s) for r in ('teacher','student') for s in (41,53,67)}
 if seen!=expected:errs.append('coverage')
 out={'study_id':'R66b','status':'PASS' if not errs else 'FAIL','errors':len(errs),'first_errors':errs[:50],'measurements':len(rows),'profiler_sha256':sha(a.profiler),'config_sha256':sha(a.config),'measurements_sha256':sha(a.measurements)};report=Path(a.report)
 if report.exists():raise FileExistsError(f'refusing to overwrite memory audit: {report}')
 report.parent.mkdir(parents=True,exist_ok=True);report.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
