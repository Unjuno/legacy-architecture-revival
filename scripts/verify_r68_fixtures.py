#!/usr/bin/env python3
"""R68 non-evidentiary mechanics checks for all path-feature slots and closure."""
import json
from pathlib import Path
import sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.r68_classical_mlp.path_features import query_path_features
from experiments.r68_classical_mlp.model import PathQueryMLP
from experiments.r68_classical_mlp.runtime import answer_queries

def main():
 for r1 in range(4):
  for r2 in range(4):
   q={'source':'s','relation':4,'target':'t'};x=query_path_features([['s',r1,'m'],['m',r2,'t']],[q])[0]
   slot=4*r1+r2
   if x[slot]!=1 or int(np.sum(x[:16]))!=1 or int(np.sum(x[16:]))!=1:raise AssertionError(f'ordered path feature mismatch {(r1,r2)}')
   rules=[(a,b,4) for a in range(4) for b in range(4)];pred=answer_queries([['s',r1,'m'],['m',r2,'t']],rules,[('s',4,'t')])
   if pred!=[True]:raise AssertionError(f'closure mismatch {(r1,r2)}')
 # Direction is source->target, so reversing both edges removes the requested path.
 reverse=query_path_features([['m',0,'s'],['t',1,'m']],[{'source':'s','relation':4,'target':'t'}])
 if reverse[0,1]!=0:raise AssertionError('direction was not respected')
 model=PathQueryMLP();x=query_path_features([['s',0,'m'],['m',1,'t']],[{'source':'s','relation':4,'target':'t'}])
 import torch
 logits=model(torch.from_numpy(x));loss=logits.sum();loss.backward()
 if logits.shape!=(1,) or not all(p.grad is not None and torch.isfinite(p.grad).all() for p in model.parameters()):raise AssertionError('MLP shape/gradient failure')
 print(json.dumps({'study_id':'R68','status':'PREFLIGHT_FIXTURES_PASS','ordered_relation_pairs_checked':16,'direction_checked':True,'mlp_parameters':sum(p.numel() for p in model.parameters()),'registered_data_generated':False},sort_keys=True))
if __name__=='__main__':main()
