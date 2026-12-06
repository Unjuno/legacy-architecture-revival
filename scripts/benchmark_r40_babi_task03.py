#!/usr/bin/env python3
"""Hardware/runtime companion for R40 isolated inference worker measurements."""
from __future__ import annotations
import argparse,json,os,platform,subprocess,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cpu_name():
 try:
  for line in Path('/proc/cpuinfo').read_text().splitlines():
   if line.lower().startswith('model name'):
    return line.split(':',1)[1].strip()
 except OSError:pass
 return platform.processor() or 'unknown'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,default=ROOT/'results/r40_babi_task03_h1_h2_h3_20261205_r1');ap.add_argument('--out',type=Path);a=ap.parse_args()
 profile=json.loads((a.run/'profile.json').read_text())
 try:freq=Path('/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor').read_text().strip()
 except OSError:freq='NOT_AVAILABLE'
 try:current_freq=Path('/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq').read_text().strip()
 except OSError:current_freq='NOT_AVAILABLE'
 try:versions=subprocess.run([sys.executable,'-m','pip','freeze'],capture_output=True,text=True,check=True).stdout.splitlines()
 except Exception:versions=[]
 report={'status':'RUNTIME_METADATA_CAPTURED','split':profile['split'],'profile_sha256':sha(a.run/'profile.json'),'predictions_sha256':sha(a.run/'predictions.jsonl'),'host':{'platform':platform.platform(),'python':sys.version,'executable':sys.executable,'cpu_model':cpu_name(),'logical_cpus':os.cpu_count(),'governor':freq,'cpu0_current_frequency_khz':current_freq,'nvidia_smi':'not used; CPU-only protocol','batch_size':1,'numeric_precision':'float32 features/weights where applicable','backend':'spaCy CPU + scikit-learn CPU','worker_thread_limits':{'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1'}},'methods':{name:{'latency_p50_ns':v['p50_latency_ns'],'latency_p95_ns':v['p95_latency_ns'],'throughput_per_second':v['throughput_per_second'],'model_bytes':v['model_bytes'],'process_peak_rss_bytes':v['process_peak_rss_bytes'],'worker_init_seconds':v['worker_init_seconds'],'worker_wall_seconds':v['worker_wall_seconds']} for name,v in profile['results'].items()},'energy':'NOT_RUN: no meter','pip_freeze':versions,'benchmark_script_sha256':sha(Path(__file__))}
 out=a.out or a.run/'benchmark.json';out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
