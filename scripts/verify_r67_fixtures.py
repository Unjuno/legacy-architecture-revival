#!/usr/bin/env python3
"""R67 implementation fixture: model mechanics and exact table runtime only."""
import json,sys,torch
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r67_multi_program'))
from model_v1 import QueryMarkedRGCN,collate_queries
from runtime import answer_queries,compile_table
row={'cluster_id':'r67_fixture','entities':['a','b','c','d'],'edges':[['a',0,'b'],['b',1,'c'],['c',2,'d']],'queries':[{'query_id':'q0','source':'a','relation':4,'target':'c','answer':'TRUE'},{'query_id':'q1','source':'a','relation':4,'target':'d','answer':'FALSE'}]}
batch=collate_queries([row]);x,es,er,ed,qs,qt,qr,y=batch
assert x.shape==(8,11) and len(y)==2 and len(es)==6
model=QueryMarkedRGCN(hidden=8,query_embedding=4);z=model(*batch[:-1]);loss=torch.nn.functional.binary_cross_entropy_with_logits(z,y);loss.backward();grads=[p.grad for p in model.parameters() if p.grad is not None];assert z.shape==(2,) and torch.isfinite(z).all() and grads and all(torch.isfinite(g).all() for g in grads)
logits=[[[0.,1.,2.,3.] for _ in range(4)] for _ in range(4)];table=compile_table(logits);assert len(table)==16 and set(h for _,_,h in table)=={7}
complete_table=[(a,b,4) for a in range(4) for b in range(4)]
assert answer_queries([['a',0,'b'],['b',1,'c']],complete_table, [('a',4,'c'),('a',4,'b')])==[True,False]
print(json.dumps({'study_id':'R67','status':'PASS','feature_shape':list(x.shape),'query_count':len(y),'table_rules':len(table),'runtime_answers':[True,False],'finite_gradients':True},sort_keys=True))
