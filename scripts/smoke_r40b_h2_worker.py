#!/usr/bin/env python3
"""Project-authored R40b fixture; checks the student worker stays spaCy-free."""
import argparse,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
OUT=ROOT/'results/r40b_worker_smoke_20261206_r5'
CODE="import json,sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]); from scripts.run_r40b_h2_confirmation import verify_original_freeze,worker; verify_original_freeze(); r=worker(sys.argv[2],sys.argv[3],int(sys.argv[4]) if sys.argv[4]!='none' else None,sys.argv[5]); Path(sys.argv[6]).write_text(json.dumps(r,indent=2,sort_keys=True)+'\\n'); print(json.dumps({'route':r['route'],'accuracy':r['metrics']['accuracy'],'runtime_modules':r['runtime_modules'],'peak_rss':r['process_peak_rss_bytes']},sort_keys=True))"
def main():
 global OUT
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=OUT);OUT=ap.parse_args().output
 if OUT.exists():raise SystemExit('preserve existing R40b smoke; choose a new archive path')
 raw=('1 Mary went to the kitchen.\n'
      '2 Mary picked up the football.\n'
      '3 Mary went to the garden.\n'
      '4 Where was the football before the garden?\tkitchen\t2 3\n'
      '5 Mary went to the office.\n')
 OUT.mkdir(parents=True)
 src=OUT/'synthetic_fixture.txt';src.write_text(raw)
 c_report=OUT/'worker_C_seed4101.json';c_out=subprocess.run([sys.executable,'-c',CODE,str(ROOT),str(src),'C','4101',str(OUT/'predictions_C_seed4101.jsonl'),str(c_report)],capture_output=True,text=True,check=True)
 obj=json.loads(c_report.read_text())
 rows=[json.loads(x) for x in (OUT/'predictions_C_seed4101.jsonl').read_text().splitlines()]
 if len(rows)!=1 or rows[0]['predicted']!='kitchen' or not rows[0]['correct']:raise SystemExit('student failed project-authored event/state/future-fact fixture')
 if obj['runtime_modules']['spacy'] or obj['runtime_modules']['torch'] or obj['runtime_modules']['transformers']:raise SystemExit('C worker imported a heavyweight runtime module')
 d_report=OUT/'worker_D.json';subprocess.run([sys.executable,'-c',CODE,str(ROOT),str(src),'D','none',str(OUT/'predictions_D.jsonl'),str(d_report)],capture_output=True,text=True,check=True)
 d_obj=json.loads(d_report.read_text());drows=[json.loads(x) for x in (OUT/'predictions_D.jsonl').read_text().splitlines()]
 if len(drows)!=1 or drows[0]['predicted']!='kitchen' or not drows[0]['correct']:raise SystemExit('teacher failed project-authored event/state/future-fact fixture')
 if not d_obj['runtime_modules']['spacy']:raise SystemExit('D teacher did not import its required spaCy runtime')
 report={'status':'PASS_SYNTHETIC_ONLY','scope':'project-authored fixture only; official test not opened','fixture_count':1,'future_fact_excluded':True,'expected_C_runtime_modules':obj['runtime_modules'],'expected_D_runtime_modules':d_obj['runtime_modules'],'C_answer':'kitchen','D_answer':'kitchen','C_worker_peak_rss_bytes':obj['process_peak_rss_bytes'],'D_worker_peak_rss_bytes':d_obj['process_peak_rss_bytes'],'C_model_bytes':obj['model_bytes'],'D_model_bytes':d_obj['model_bytes'],'runner_sha256':__import__('hashlib').sha256((ROOT/'scripts/run_r40b_h2_confirmation.py').read_bytes()).hexdigest(),'smoke_script_sha256':__import__('hashlib').sha256(Path(__file__).read_bytes()).hexdigest()}
 (OUT/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True))
 (OUT/'README.md').write_text('# R40b isolated-worker synthetic smoke\n\n**PASS_SYNTHETIC_ONLY.** A project-authored event chain was run in fresh worker processes after checking the original frozen source, train data and environment. Both frozen teacher D and student C returned `kitchen`; the future fact was excluded. C loaded no spaCy, Torch or Transformers module; D loaded spaCy. This validates worker runtime separation only, not test performance.\n\nReproduce with Python 3.12 using the R40 pinned dependency lock and spaCy model wheel: `python scripts/smoke_r40b_h2_worker.py`. Verify the archive with `sha256sum -c SHA256SUMS` from this directory. The official test remained unopened.\n')
 (OUT/'SHA256SUMS').write_text(''.join(f"{__import__('hashlib').sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='SHA256SUMS'))
if __name__=='__main__':main()
