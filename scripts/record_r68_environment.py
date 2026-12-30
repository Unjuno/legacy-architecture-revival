#!/usr/bin/env python3
"""Capture R68 host/backend/thread metadata before scoring."""
import argparse,json,os,platform,sys
from pathlib import Path
import numpy as np,torch
def read(p):
 try:return Path(p).read_text().strip()
 except OSError:return 'UNAVAILABLE'
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();affinity=sorted(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else None
 out={'study_id':'R68','platform':platform.platform(),'machine':platform.machine(),'processor':platform.processor() or 'UNAVAILABLE','cpu_model':next((line.split(':',1)[1].strip() for line in Path('/proc/cpuinfo').read_text().splitlines() if line.lower().startswith('model name')),'UNAVAILABLE') if Path('/proc/cpuinfo').exists() else 'UNAVAILABLE','os_cpu_count':os.cpu_count(),'process_cpu_affinity':affinity,'visible_affinity_cpu_count':len(affinity) if affinity is not None else None,'cpu0_current_frequency_khz':read('/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq'),'cpu0_scaling_governor':read('/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor'),'python':sys.version,'numpy':np.__version__,'torch':torch.__version__,'torch_backend':'CPU','precision':'FP32','threads_expected':1,'energy':'NOT_MEASURED'}
 out['status']='PASS' if out['cpu_model']!='UNAVAILABLE' else 'PARTIAL_CPU_METADATA';dest=Path(a.output)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
