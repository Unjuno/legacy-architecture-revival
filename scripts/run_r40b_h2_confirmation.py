#!/usr/bin/env python3
"""One-time R40b H2 confirmation runner using isolated, route-specific workers."""
import argparse,datetime,hashlib,json,os,pickle,resource,subprocess,sys,time,importlib.metadata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts import run_r40_babi_task03 as r40
OUT=ROOT/'results/r40b_h2_test_confirmation_20261206_r1'
INPUT=OUT/'input_manifest.json'
CODE_MANIFEST=ROOT/'research/R40B_SOURCE_SHA256SUMS.txt'
ORIGINAL=ROOT/'results/r40_babi_task03_h1_h2_h3_20261205_r1'
SEEDS=(4101,4102,4103)
def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p): return sha(Path(p).read_bytes())
def load_manifest():
 m=json.loads(INPUT.read_text())
 if m.get('study_id')!='R40b' or m.get('decoded_or_parsed') is not False or m.get('scored') is not False: raise SystemExit('invalid/consumed R40b input manifest')
 if m.get('r40b_code_manifest_sha256')!=file_sha(CODE_MANIFEST): raise SystemExit('R40b code manifest identity mismatch')
 for row in m['r40b_sources']:
  if file_sha(ROOT/row['path'])!=row['sha256']: raise SystemExit(f"R40b code hash mismatch: {row['path']}")
 return m
def verify_original_freeze():
 frozen=json.loads((ROOT/'experiments/babi_task03_h1_h2_h3/freeze_manifest.json').read_text())
 if frozen.get('test_accessed') is not False:raise SystemExit('original R40 test must remain closed')
 code={'runner':ROOT/'scripts/run_r40_babi_task03.py','verifier':ROOT/'scripts/verify_r40_babi_task03.py','benchmark':ROOT/'scripts/benchmark_r40_babi_task03.py','analysis':ROOT/'scripts/analyze_r40_babi_task03.py','freeze_script':ROOT/'scripts/create_r40_freeze_manifest.py','finalizer':ROOT/'scripts/finalize_r40_archive.py','fixture_smoke':ROOT/'scripts/smoke_r40_implementations.py','core':ROOT/'experiments/babi_task03_h1_h2_h3/core.py','representations':ROOT/'experiments/babi_task03_h1_h2_h3/representations.py','models':ROOT/'experiments/babi_task03_h1_h2_h3/models.py','dependency_lock':ROOT/'experiments/babi_task03_h1_h2_h3/requirements-lock.txt','plan':ROOT/'research/R40_BABI_TASK03_H1_H2_H3_PLAN.md'}
 for key,path in code.items():
  if frozen.get('code_sha256',{}).get(key)!=file_sha(path):raise SystemExit(f'original R40 frozen source hash mismatch: {key}')
 if frozen.get('source_archive_sha256')!=file_sha(r40.ARCHIVE) or frozen.get('train_sha256')!=file_sha(r40.TRAIN) or frozen.get('test_accessed') is not False:raise SystemExit('original R40 source identity mismatch')
 locked=sorted(x for x in (ROOT/'experiments/babi_task03_h1_h2_h3/requirements-lock.txt').read_text().splitlines() if x and not x.startswith('#'))
 if r40.package_list()!=frozen.get('package_freeze') or r40.package_list()!=locked:raise SystemExit('reconstructed R40 Python package lock mismatch')
 if importlib.metadata.version('spacy')!='3.8.0' or importlib.metadata.version('en-core-web-sm')!='3.8.0':raise SystemExit('R40 spaCy/model version mismatch')
 model_root=Path(importlib.metadata.distribution('en-core-web-sm').locate_file('en_core_web_sm'));h=hashlib.sha256()
 for p in sorted(x for x in model_root.rglob('*') if x.is_file() and '__pycache__' not in x.parts):h.update(p.relative_to(model_root).as_posix().encode());h.update(b'\0');h.update(p.read_bytes())
 if h.hexdigest()!='790f7d5c235e1667bda3fce5cad75fbbb2958d5b147702024cd948d494602502':raise SystemExit('canonical R40 model tree hash mismatch')
 if frozen.get('model_wheel_sha256')!='1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85':raise SystemExit('R40 published model wheel SHA mismatch')
 sums=ORIGINAL/'SHA256SUMS';expected={line.split('  ',1)[1]:line.split('  ',1)[0] for line in sums.read_text().splitlines() if '  ' in line}
 for seed in SEEDS:
  p=ORIGINAL/f'C_seed{seed}.pkl'
  if expected.get(p.name)!=file_sha(p):raise SystemExit(f'frozen C artifact hash mismatch: {p.name}')
 return frozen
def metrics(rows):
 vals=sorted(int(x['latency_ns']) for x in rows)
 def pct(p): return vals[min(len(vals)-1,max(0,int(round(p*(len(vals)-1)))))] if vals else None
 return {'n':len(rows),'accuracy':sum(bool(x['correct']) for x in rows)/len(rows) if rows else None,'latency_p50_ns':pct(.5),'latency_p95_ns':pct(.95),'throughput_per_second':(1e9*len(rows)/sum(vals)) if vals else None}
def cpu_name():
 try:
  for line in Path('/proc/cpuinfo').read_text().splitlines():
   if line.lower().startswith('model name'):return line.split(':',1)[1].strip()
 except OSError:pass
 return __import__('platform').processor() or 'unknown'
def worker(data_path,method,seed,out_path):
 if method=='C' and seed not in SEEDS:raise SystemExit('C worker requires one frozen R40 seed')
 if method=='D' and seed is not None:raise SystemExit('D worker has no model seed')
 out_path=Path(out_path)
 if out_path.exists():raise SystemExit(f'preserve existing worker output: {out_path}')
 raw=Path(data_path).read_bytes(); stories,errors=r40.parse_stories(raw.decode('utf-8'))
 if errors: raise SystemExit(f'test source parse errors: {len(errors)}')
 label=method if seed is None else f'{method}_seed{seed}'
 started=time.perf_counter()
 if method=='D':
  parser=r40.SpacyEventParser().parse;model_root=Path(importlib.metadata.distribution('en-core-web-sm').locate_file('en_core_web_sm'));model_bytes=sum(p.stat().st_size for p in model_root.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
 else:
  model_path=ORIGINAL/f'{label}.pkl';parser=pickle.loads(model_path.read_bytes()).parse;model_bytes=model_path.stat().st_size
 init=time.perf_counter()-started
 rows,coverage=r40.eval_symbolic(stories,parser,label)
 peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024
 obj={'study_id':'R40b','route':label,'split':'test','stories':len(stories),'predictions':len(rows),'coverage':coverage,'metrics':metrics(rows),'init_seconds':init,'process_peak_rss_bytes':peak,'model_bytes':model_bytes,'runtime_modules':{'spacy':'spacy' in sys.modules,'torch':'torch' in sys.modules,'transformers':'transformers' in sys.modules},'predictions_sha256':sha((''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows)).encode())}
 out_path.parent.mkdir(parents=True,exist_ok=True)
 out_path.write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows))
 return obj
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=OUT);ap.add_argument('--worker-method',choices=['D','C']);ap.add_argument('--worker-seed',type=int);ap.add_argument('--worker-data',type=Path);ap.add_argument('--worker-report',type=Path);a=ap.parse_args()
 m=load_manifest()
 if a.worker_method:
  if a.worker_data is None or a.worker_report is None: raise SystemExit('worker requires --worker-data and --worker-report')
  if file_sha(a.worker_data)!=m['member_sha256']: raise SystemExit('worker test input hash mismatch')
  # This verification hashes the canonical model tree without importing spaCy;
  # the student worker must keep the teacher parser out of its runtime.
  verify_original_freeze()
  report=worker(a.worker_data,a.worker_method,a.worker_seed,a.output)
  Path(a.worker_report).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({'route':report['route'],'accuracy':report['metrics']['accuracy'],'runtime_modules':report['runtime_modules'],'peak_rss_bytes':report['process_peak_rss_bytes']},sort_keys=True));return
 frozen=verify_original_freeze()
 if a.output!=OUT: raise SystemExit('R40b output path is fixed by the preregistration')
 profile_path=OUT/'profile.json'
 if profile_path.exists() or (OUT/'attempt.json').exists(): raise SystemExit('R40b test scoring already started; preserve its attempt and do not rerun')
 # Re-extract only after the committed byte-hash manifest passes. Retain the exact source bytes.
 with __import__('tarfile').open(ROOT/m['source_archive'],'r:gz') as tf:
  f=tf.extractfile(m['member'])
  if f is None: raise SystemExit('frozen test member missing')
  raw=f.read()
 if len(raw)!=m['member_bytes'] or sha(raw)!=m['member_sha256']: raise SystemExit('frozen test input hash mismatch')
 OUT.mkdir(parents=True,exist_ok=True);data_path=OUT/'test_source.txt'
 if data_path.exists(): raise SystemExit('preserve existing test source; scoring has likely started')
 attempt={'study_id':'R40b','status':'STARTED','started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'test_member_sha256':m['member_sha256'],'planned_routes':['D','C_seed4101','C_seed4102','C_seed4103'],'rescore_permitted':False}
 (OUT/'attempt.json').write_text(json.dumps(attempt,indent=2,sort_keys=True)+'\n')
 data_path.write_bytes(raw)
 routes=[('D',None),('C',4101),('C',4102),('C',4103)]; summaries={};start_all=time.perf_counter()
 try:
  for method,seed in routes:
   label=method if seed is None else f'{method}_seed{seed}';pred=OUT/f'predictions_{label}.jsonl';report=OUT/f'worker_{label}.json'
   if pred.exists() or report.exists():raise SystemExit(f'preserve partial route output for {label}; no rescore')
   cmd=[sys.executable,str(Path(__file__).resolve()),'--worker-method',method,'--worker-data',str(data_path),'--worker-report',str(report),'--output',str(pred)]
   if seed is not None:cmd+=['--worker-seed',str(seed)]
   t=time.perf_counter();subprocess.run(cmd,check=True,env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1'});worker_wall=time.perf_counter()-t
   obj=json.loads(report.read_text());obj['worker_wall_seconds_including_startup']=worker_wall;summaries[label]=obj
 except BaseException as exc:
  attempt.update({'status':'FAILED_OR_INTERRUPTED_AFTER_TEST_ACCESS','failed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'error_type':type(exc).__name__,'error':str(exc),'completed_routes':sorted(summaries)})
  (OUT/'attempt.json').write_text(json.dumps(attempt,indent=2,sort_keys=True)+'\n');raise
 all_rows={k:[json.loads(x) for x in (OUT/f'predictions_{k}.jsonl').read_text().splitlines() if x] for k in summaries}
 expected={(x['story_id'],x['line_id'],x['gold']) for x in all_rows['D']}
 if not expected or any({(x['story_id'],x['line_id'],x['gold']) for x in rows}!=expected for rows in all_rows.values()): raise SystemExit('route row identity mismatch; preserve outputs')
 profile={'study_id':'R40b','status':'CONFIRMATION_SCORED','split':'test','member':m['member'],'member_sha256':m['member_sha256'],'input_manifest_sha256':file_sha(INPUT),'r40_freeze_manifest_sha256':file_sha(ROOT/'experiments/babi_task03_h1_h2_h3/freeze_manifest.json'),'r40_frozen_code_manifest_identity':frozen.get('code_sha256',{}).get('runner'),'host':{'platform':__import__('platform').platform(),'python':sys.version,'cpu_model':cpu_name(),'logical_cpus':os.cpu_count(),'governor':_read('/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor'),'frequency_khz':_read('/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq'),'backend':'CPU; spaCy / scikit-learn','precision':'float32 where applicable','batch_size':1,'thread_limits':{'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1'}},'route_results':summaries,'scoring_wall_seconds':time.perf_counter()-start_all,'offline_costs':'R40 fit/extraction costs retained in original R40 report; not repeated or charged to serving latency','energy':'NOT_MEASURED'}
 profile_path.write_text(json.dumps(profile,indent=2,sort_keys=True)+'\n')
 attempt.update({'status':'SCORING_COMPLETE','completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'routes':sorted(summaries)})
 (OUT/'attempt.json').write_text(json.dumps(attempt,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R40b','split':'test','routes':{k:v['metrics']['accuracy'] for k,v in summaries.items()}},sort_keys=True))
def _read(path):
 try:return Path(path).read_text().strip()
 except OSError:return 'NOT_AVAILABLE'
if __name__=='__main__':main()
