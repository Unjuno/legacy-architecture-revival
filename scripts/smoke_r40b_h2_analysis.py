#!/usr/bin/env python3
"""Synthetic-only fixture for R40b paired bootstrap and H2 adjudication."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/r40b_analysis_smoke_20261206_r3'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 global OUT
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=OUT);OUT=ap.parse_args().output
 if OUT.exists():raise SystemExit('preserve existing analysis smoke; choose a new archive path')
 OUT.mkdir(parents=True); routes=['D']+[f'C_seed{s}' for s in (4101,4102,4103)]; route_results={}
 for route in routes:
  rows=[]
  for sid in range(3):rows.append({'story_id':sid,'line_id':sid+2,'gold':'kitchen','predicted':'kitchen','correct':True,'latency_ns':6000000 if route=='D' else 2000000,'method':route})
  p=OUT/f'predictions_{route}.jsonl';p.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rows))
  route_results[route]={'metrics':{'accuracy':1.0},'model_bytes':15000000 if route=='D' else 40445,'process_peak_rss_bytes':150000000 if route=='D' else 110000000,'runtime_modules':{'spacy':route=='D','torch':False,'transformers':False},'predictions':len(rows),'predictions_sha256':sha(p)}
 (OUT/'profile.json').write_text(json.dumps({'study_id':'R40b','status':'CONFIRMATION_SCORED','split':'test','route_results':route_results},indent=2,sort_keys=True)+'\n')
 (OUT/'replay.json').write_text(json.dumps({'study_id':'R40b','status':'PASS'},indent=2)+'\n')
 subprocess.run([sys.executable,str(ROOT/'scripts/analyze_r40b_h2_confirmation.py'),'--output',str(OUT)],check=True)
 subprocess.run([sys.executable,str(ROOT/'scripts/verify_r40b_bootstrap.py'),'--output',str(OUT)],check=True)
 result=json.loads((OUT/'analysis.json').read_text())
 audit=json.loads((OUT/'bootstrap_audit.json').read_text())
 if result.get('H2')!='PASS' or result.get('status')!='PASS' or audit.get('status')!='PASS':raise SystemExit('synthetic H2 analysis/bootstrap fixture failed')
 report={'status':'PASS_SYNTHETIC_ONLY','scope':'three project-authored synthetic story rows; no bAbI test source read','expected_H2':'PASS','observed_H2':result['H2'],'bootstrap_audit':audit['status'],'bootstrap_draws':result['draws'],'per_seed_speed_lower_ci':{k:v['speedup_ci95']['lower'] for k,v in result['per_seed'].items()}}
 (OUT/'smoke_report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
