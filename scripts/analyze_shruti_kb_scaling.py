#!/usr/bin/env python3
"""Paired query-bootstrap latency ratios for the frozen SHRUTI KB scaling run."""
import argparse,json,random,statistics,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; DEFAULT_ARCH='results/shruti_kb_scaling_20261204_r1'
METHODS=('indexed_backward','scan_backward','bottom_up'); COMPS=(('indexed_backward','scan_backward'),('indexed_backward','bottom_up'),('scan_backward','bottom_up'))
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--run',default=DEFAULT_ARCH); args=ap.parse_args(); ARCH=ROOT/args.run; OUT=ARCH/'timing_bootstrap.json'
 rows=[json.loads(x) for x in (ARCH/'query_timings.jsonl').read_text().splitlines()]; groups={}
 for r in rows:groups.setdefault((r['seed'],r['stratum'],r['n_distractor_objects'],r['method'],r['query_id']),[]).append(r['latency_seconds'])
 cells=sorted({(r['seed'],r['stratum'],r['n_distractor_objects']) for r in rows}); results=[]
 for seed,st,n in cells:
  per={m:[statistics.median(groups[(seed,st,n,m,q)]) for q in range(40)] for m in METHODS}
  for a,b in COMPS:
   vals=[]; rng=random.Random(seed*1000003+n*17+(0 if st=='disjoint' else 1)+sum(map(ord,a+b)))
   for _ in range(2000):
    ids=[rng.randrange(40) for _ in range(40)]
    ma=statistics.median(per[a][i] for i in ids);mb=statistics.median(per[b][i] for i in ids)
    vals.append(ma/max(mb,1e-15))
   vals.sort(); results.append({'seed':seed,'stratum':st,'n_distractor_objects':n,'ratio':a+'/'+b,'median_ratio':statistics.median(per[a])/max(statistics.median(per[b]),1e-15),'paired_bootstrap_95_percentile_ci':[vals[49],vals[1949]],'bootstrap_replicates':2000,'query_ids':40})
 OUT.write_text(json.dumps({'method':'paired query-ID bootstrap; each query latency is median of five reps','results':results},indent=2)+'\n')
 print(OUT)
if __name__=='__main__':main()
