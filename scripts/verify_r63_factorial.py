#!/usr/bin/env python3
"""Audit the R63 design matrix without generating any dataset rows."""
from __future__ import annotations
import itertools,json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 d=json.loads((ROOT/'experiments/r63_text_to_graph/schema_factorial_v1.json').read_text())
 rel=d['relations']; schemas=list(itertools.permutations(rel,3)); role=Counter();unused=Counter()
 for s in schemas:
  for i,r in enumerate(s):role[(i,r)]+=1
  unused[next(r for r in rel if r not in s)]+=1
 errors=[]
 if len(schemas)!=d['schema_count']:errors.append('schema_count')
 for i in range(3):
  if len({role[(i,r)] for r in rel})!=1:errors.append(f'role_{i}_unbalanced')
 if len({unused[r] for r in rel})!=1:errors.append('unused_unbalanced')
 cells=list(itertools.product(range(len(schemas)),range(2),['TRUE','UNKNOWN']))
 if len(cells)!=len(schemas)*4:errors.append('cell_count')
 if 'full one-step closure' not in d['query_semantics']:errors.append('label_sampler_not_closure_based')
 report={'status':'PASS_DESIGN_MATRIX' if not errors else 'FAIL_DESIGN_MATRIX','schema_count':len(schemas),
  'counts_by_role':{['body1','body2','head'][i]:{r:role[(i,r)] for r in rel} for i in range(3)},
  'unused_counts':dict(unused),'schema_orientation_answer_cells':len(cells),'errors':errors,
  'dataset_generated':False,'independent_reviewer_status':'NOT_AVAILABLE'}
 print(json.dumps(report,indent=2,sort_keys=True))
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
