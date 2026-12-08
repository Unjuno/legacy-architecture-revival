#!/usr/bin/env python3
"""Profile registered R104 cluster bootstrap workload on synthetic vectors only."""
from __future__ import annotations
import json,resource,sys,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from experiments.r104_role_aware_pooling.score_development import bootstrap_delta,bootstrap_mean,bootstrap_noninferiority

def main():
 rng=np.random.Generator(np.random.PCG64(8));n=4800
 A=rng.random(n);F=rng.random((3,n));M=rng.random((3,n));P=rng.random((3,n));start=time.perf_counter();cpu=time.process_time()
 for arr in (A,F,M,P,A,F,M,P,A,F):bootstrap_mean(arr)
 for x,y in ((P,A),(P,F),(P,M),(P,M)):bootstrap_delta(x,y)
 bootstrap_noninferiority(P,A,F)
 report={'status':'PASS_SYNTHETIC_BOOTSTRAP_COST_PROFILE','clusters':n,'resamples_per_call':20000,'ci_calls':10,'paired_delta_calls':4,'noninferiority_calls':1,'total_bootstrap_calls':15,'wall_seconds':time.perf_counter()-start,'process_cpu_seconds':time.process_time()-cpu,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'labels_or_task_rows_used':False,'seed':20261208}
 print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__':main()
