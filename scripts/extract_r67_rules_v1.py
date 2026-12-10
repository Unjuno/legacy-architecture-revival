#!/usr/bin/env python3
"""Compile 16 relation rules from query-marked R-GCN probe logits."""
import argparse, hashlib, json, sys, time
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r67_multi_program'))
from model_v1 import QueryMarkedRGCN, collate_queries
from runtime import compile_table

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--teacher-dir',required=True);p.add_argument('--config',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 out=Path(a.output)
 if out.exists(): raise FileExistsError(out)
 out.mkdir(parents=True);(out/'runtime_tables').mkdir();cfg=json.loads(Path(a.config).read_text());torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);extract_start=time.perf_counter()
 probes=[]
 for left in range(4):
  row=[]
  for right in range(4):
   qs=[{'query_id':f'p_{left}_{right}_{head}','source':'a','relation':head,'target':'c','answer':'FALSE'} for head in range(4,8)]
   graph={'cluster_id':f'probe_{left}_{right}','entities':['a','b','c'],'edges':[['a',left,'b'],['b',right,'c']],'queries':qs}
   row.append(graph)
  probes.append(row)
 allout={}
 for seed in cfg['teacher']['seeds']:
  model=QueryMarkedRGCN(hidden=cfg['teacher']['width']);state=torch.load(Path(a.teacher_dir)/'models'/f'rgcn_seed{seed}.pt',map_location='cpu',weights_only=True);model.load_state_dict(state);model.eval();matrix=[]
  for left in range(4):
   rr=[]
   for right in range(4):
    with torch.no_grad(): scores=model(*collate_queries([probes[left][right]])[:-1]).tolist()
    rr.append([float(x) for x in scores])
   matrix.append(rr)
  rules=compile_table(matrix);rule_rows=[{'body1':x,'body2':y,'head':z} for x,y,z in rules];runtime_file=out/'runtime_tables'/f'rules_seed{seed}.json';runtime_file.write_text(json.dumps(rule_rows,separators=(',',':'))+'\n');allout[str(seed)]={'probe_logits':matrix,'rules':rule_rows,'runtime_table_sha256':sha(runtime_file),'runtime_table_bytes':runtime_file.stat().st_size}
 (out/'extracted_rules.json').write_text(json.dumps({'status':'RULES_COMPILED_FROM_TEACHER_PROBES','config_sha256':sha(a.config),'teacher_training_sha256':sha(Path(a.teacher_dir)/'teacher_training.json'),'extraction_wall_seconds':time.perf_counter()-extract_start,'seeds':allout},indent=2,sort_keys=True)+'\n')
 print(json.dumps({'status':'RULES_COMPILED','seeds':{k:len(v['rules']) for k,v in allout.items()}},sort_keys=True))
if __name__=='__main__':main()
