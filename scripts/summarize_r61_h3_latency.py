#!/usr/bin/env python3
"""Descriptive latency/throughput summary; does not change the preregistered gate."""
import argparse,json
from pathlib import Path
import numpy as np
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--classical',type=Path,required=True);ap.add_argument('--rgcn',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();out={}
 for name,path in [('classical',a.classical),('rgcn',a.rgcn)]:
  x=np.array([json.loads(z)['latency_ns'] for z in (path/'latencies.jsonl').read_text().splitlines()],dtype=np.float64)
  out[name]={'samples':int(len(x)),'mean_latency_us':float(x.mean()/1e3),'median_latency_us':float(np.median(x)/1e3),'p95_latency_us':float(np.quantile(x,.95)/1e3),'single_worker_batch_one_throughput_qps':float(1e9/x.mean())}
 out['interpretation']='Descriptive reciprocal mean batch-one latency; excludes process startup and input file parsing. H3 gate remains based on paired cluster-bootstrap latency ratio in analysis.json.'
 a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
