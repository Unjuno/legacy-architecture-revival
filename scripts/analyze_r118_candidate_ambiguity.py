#!/usr/bin/env python3
"""Descriptive post-hoc R118 candidate ambiguity analysis; no tuning or fit."""
import argparse,json
from pathlib import Path
import numpy as np
BINS=[('unique',lambda n:n==1),('2_to_8',lambda n:2<=n<=8),('9_to_64',lambda n:9<=n<=64),('65_plus',lambda n:n>=65)]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--results',required=True);ap.add_argument('--out',required=True);a=ap.parse_args(); d=json.loads(Path(a.results).read_text())
 seeds={}; shared=None
 for seed,rec in d['per_seed'].items():
  routes=rec['routes']; counts=np.asarray([x['candidate_count'] for x in routes['A']],dtype=int)
  if shared is None: shared=counts.tolist()
  elif shared!=counts.tolist(): raise SystemExit('candidate sets differ across model seeds')
  bins={}
  for name,pred in [('A','A'),('MLP_high','MLP_high'),('KNN_high','KNN_high')]:
   rows=routes[pred]
   for label,fn in BINS:
    ix=np.asarray([fn(n) for n in counts]); num=int(ix.sum()); correct=sum(bool(row['equivalent']) for row,keep in zip(rows,ix) if keep)
    bins.setdefault(label,{})[name]={'n':num,'correct':correct,'rate':correct/num if num else None,'uniform_candidate_reference':float(np.mean(1/counts[ix])) if num else None}
  flips={}
  for label,fn in BINS:
   ix=[i for i,n in enumerate(counts) if fn(n)]
   m=routes['MLP_high'];k=routes['KNN_high']
   flips[label]={'n':len(ix),'both_correct':sum(m[i]['equivalent'] and k[i]['equivalent'] for i in ix),'mlp_only':sum(m[i]['equivalent'] and not k[i]['equivalent'] for i in ix),'knn_only':sum(k[i]['equivalent'] and not m[i]['equivalent'] for i in ix),'both_wrong':sum(not m[i]['equivalent'] and not k[i]['equivalent'] for i in ix)}
  seeds[seed]={'candidate_bins':bins,'paired_outcomes_mlp_high_vs_knn_high':flips}
 out={'status':'POSTHOC_DESCRIPTIVE_R118_AMBIGUITY_DIAGNOSTIC','source_results_sha256':__import__('hashlib').sha256(Path(a.results).read_bytes()).hexdigest(),'n':len(shared),'candidate_count_median':int(np.median(shared)),'candidate_count_max':max(shared),'unique_candidate_n':sum(n==1 for n in shared),'multiple_candidate_n':sum(n>1 for n in shared),'mean_inverse_candidate_count':float(np.mean(1/np.asarray(shared,dtype=float))),'bins_are_descriptive_not_preregistered':True,'interpretation_limit':'The inverse candidate count is a reference expected exact-match rate only under a uniform prior among candidates consistent with the observed memberships. It is not a formal upper bound when other task-generation or training information changes posterior odds. This same development set was already evaluated; this diagnostic is not confirmatory and must not be used to tune a test result.','per_seed':seeds}
 Path(a.out).write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out,indent=2))
if __name__=='__main__':main()
