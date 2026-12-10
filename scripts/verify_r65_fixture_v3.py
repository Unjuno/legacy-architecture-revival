#!/usr/bin/env python3
"""Tiny mechanics fixture for query-marked R65 v3 teacher."""
import json, torch, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.r65_neural_to_rule.model_v3 import QueryMarkedRGCN, collate_queries
row={"cluster_id":"fixture","entities":["a","b","c","d"],"edges":[["a",0,"b"],["b",1,"c"],["c",2,"d"]],"queries":[{"source":"a","relation":4,"target":"c","answer":"TRUE"},{"source":"a","relation":4,"target":"d","answer":"FALSE"}]}
b=collate_queries([row]); x,es,er,ed,qs,qt,qr,y=b
assert x.shape==(8,11) and len(y)==2 and len(es)==6
assert torch.equal(x[qs,-2],torch.ones(2)) and torch.equal(x[qt,-1],torch.ones(2))
assert int(qs[0]) != int(qs[1])
m=QueryMarkedRGCN(hidden=8,query_embedding=4); out=m(*b[:-1]); assert out.shape==(2,) and torch.isfinite(out).all()
loss=torch.nn.functional.binary_cross_entropy_with_logits(out,y); loss.backward(); assert any(p.grad is not None for p in m.parameters()) and all(torch.isfinite(p.grad).all() for p in m.parameters() if p.grad is not None)
print(json.dumps({"status":"PASS","query_graph_nodes":int(x.shape[0]),"queries":len(y),"features_per_node":int(x.shape[1]),"finite_gradients":True},sort_keys=True))
