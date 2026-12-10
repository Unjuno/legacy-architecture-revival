#!/usr/bin/env python3
"""Paired seven-repeat R86 route benchmark with isolated workers."""
from __future__ import annotations
import argparse,json,os,selectors,subprocess,sys,time,traceback
from pathlib import Path
from common import sha,verify_lock,verify_checkpoint_set
REPEATS=7;QS=(1,16,64,256);SEEDS=(8517,8529,8543);RSS_TOLERANCE_KIB=4096;WALL_BUDGET_SECONDS=12*60*60;PEAK_RSS_BUDGET_KIB=8*1024*1024

def vmhwm(pid):
 p=Path(f'/proc/{pid}/status')
 if not p.is_file():return None
 for line in p.read_text().splitlines():
  if line.startswith('VmHWM:'):return int(line.split()[1])
 return None

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,required=True);ap.add_argument('--data-audit',type=Path,required=True);ap.add_argument('--code-lock',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
 if a.out.exists():raise SystemExit(f'refusing existing benchmark output: {a.out}')
 lock=verify_lock(a.code_lock);verify_checkpoint_set(lock);audit=json.loads(a.data_audit.read_text())
 if audit.get('status')!='PASS_R86_CONFIRM_DATA_AUDIT' or audit.get('code_lock_sha256')!=sha(a.code_lock):raise ValueError('passing matching data audit required')
 if audit.get('data_hashes',{}).get('confirm_inputs.jsonl')!=sha(a.archive/'confirm_inputs.jsonl') or audit.get('data_hashes',{}).get('timing_subsets.jsonl')!=sha(a.archive/'timing_subsets.jsonl'):raise ValueError('audit data-file hashes do not match')
 a.out.mkdir(parents=True);(a.out/'predictions').mkdir();(a.out/'timings').mkdir()
 progress_path=a.out/'benchmark_progress.json';progress={'status':'BENCHMARK_IN_PROGRESS','repeats':REPEATS,'wall_budget_seconds':WALL_BUDGET_SECONDS,'peak_rss_budget_kib':PEAK_RSS_BUDGET_KIB,'runs_completed':[],'warning':'Partial benchmark outputs must not be scored; do not resume this output directory.'}
 progress_path.write_text(json.dumps(progress,indent=2,sort_keys=True)+'\n');runs=[];study_started=time.monotonic()
 try:
  for q in QS:
   for repeat in range(REPEATS):
    jobs=[('marker',None)] + [('gnn',s) for s in SEEDS]
    if (q+repeat)%2:jobs=list(reversed(jobs))
    if repeat%2:jobs=[jobs[0],*jobs[1:][::-1]]
    for route,seed in jobs:
     suffix=f'{route}_seed{seed if seed is not None else "none"}_Q{q}_rep{repeat:02d}'
     output=a.out/'predictions'/f'{suffix}.jsonl';timing=a.out/'timings'/f'{suffix}.jsonl'
     cmd=[sys.executable,str(Path(__file__).with_name('route_worker.py')),'--archive',str(a.archive),'--data-audit',str(a.data_audit),'--code-lock',str(a.code_lock),'--route',route,'--q',str(q),'--repeat',str(repeat),'--out',str(output),'--timings',str(timing)]
     if seed is not None:cmd+=['--seed',str(seed)]
     remaining=WALL_BUDGET_SECONDS-(time.monotonic()-study_started)
     if remaining<=0:raise TimeoutError('R86 12-hour study wall-clock budget exhausted before next worker')
     started=time.perf_counter_ns();child=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
     selector=selectors.DefaultSelector();selector.register(child.stdout,selectors.EVENT_READ)
     ready=selector.select(timeout=remaining);selector.close()
     if not ready:
      child.kill();child.wait();raise TimeoutError(f'worker exceeded remaining R86 wall budget: {suffix}')
     line=child.stdout.readline()
     if not line:
      err=child.stderr.read();child.wait();raise RuntimeError(f'worker failed ({suffix}): {err}')
     report=json.loads(line);high=vmhwm(report['pid']);
     report['peak_rss_vmhwm_kib']=high
     report['rss_crosscheck_abs_diff_kib']=abs(high-report['peak_rss_ru_maxrss_kib']) if high is not None else None
     report['rss_status']='MEASURED' if high is not None and report['rss_crosscheck_abs_diff_kib']<=RSS_TOLERANCE_KIB else 'NOT_MEASURED'
     child.stdin.write('continue\n');child.stdin.flush();child.stdin.close();child.wait();elapsed=time.perf_counter_ns()-started
     if child.returncode:raise RuntimeError(f'worker exit failure ({suffix}): {child.stderr.read()}')
     report['startup_inclusive_wall_ns']=elapsed;report['repeat']=repeat;runs.append(report)
     progress['runs_completed'].append({k:report[k] for k in ('route','seed','q','repeat','request_total_ns','startup_inclusive_wall_ns','output_sha256','timings_sha256','rss_status')})
     progress_path.write_text(json.dumps(progress,indent=2,sort_keys=True)+'\n')
     if report['peak_rss_ru_maxrss_kib']>PEAK_RSS_BUDGET_KIB:raise MemoryError(f'worker exceeded R86 8-GiB RSS budget: {suffix}/{report["peak_rss_ru_maxrss_kib"]} KiB')
  report={'status':'ROUTE_TIMING_COMPLETE_UNSCORED','archive_sha256':sha(a.archive/'SHA256SUMS'),'data_audit_sha256':sha(a.data_audit),'code_lock_sha256':sha(a.code_lock),'repeats':REPEATS,'Q_values':list(QS),'seeds':list(SEEDS),'route_order':'alternating marker/GNN order and rotating GNN seed order by Q/repeat','rss_crosscheck_tolerance_kib':RSS_TOLERANCE_KIB,'wall_budget_seconds':WALL_BUDGET_SECONDS,'elapsed_study_wall_seconds':time.monotonic()-study_started,'peak_rss_budget_kib':PEAK_RSS_BUDGET_KIB,'gold_opened':False,'runs':runs}
  (a.out/'benchmark_report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
  progress.update({'status':'ROUTE_TIMING_COMPLETE_UNSCORED','run_count':len(runs)});progress_path.write_text(json.dumps(progress,indent=2,sort_keys=True)+'\n')
 except BaseException as e:
  progress.update({'status':'BENCHMARK_FAILED_PARTIAL_DO_NOT_SCORE','error_type':type(e).__name__,'error':str(e),'traceback':traceback.format_exc(),'partial_files':{}})
  for p in sorted(a.out.rglob('*')):
   if p.is_file() and p!=progress_path:progress['partial_files'][p.relative_to(a.out).as_posix()]=sha(p)
  progress_path.write_text(json.dumps(progress,indent=2,sort_keys=True)+'\n');raise
 files=sorted(p for p in a.out.rglob('*') if p.is_file() and p.name!='SHA256SUMS')
 (a.out/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.relative_to(a.out).as_posix()}\n' for p in files))
 print(json.dumps({'status':report['status'],'runs':len(runs),'rss_measured':sum(x['rss_status']=='MEASURED' for x in runs)},indent=2))
if __name__=='__main__':main()
