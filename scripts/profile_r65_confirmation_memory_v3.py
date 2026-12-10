#!/usr/bin/env python3
"""Isolated-worker peak RSS for one R65 v3 request route, streaming JSONL."""
import argparse,json,os,resource,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
def main():
 p=argparse.ArgumentParser();p.add_argument('--route',choices=['teacher','student'],required=True);p.add_argument('--confirmation',required=True);p.add_argument('--teacher-dir',required=True);p.add_argument('--extraction',required=True);p.add_argument('--config',default='experiments/r65_neural_to_rule/configuration_v3.json');p.add_argument('--seed',type=int,default=41);a=p.parse_args()
 for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
 rules=None;model=None
 if a.route=='student':
  from experiments.r65_neural_to_rule.runtime import answer_queries
  rules=json.loads(Path(a.extraction).read_text())['seeds'][str(a.seed)]['rules'];rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in rules]
 else:
  import torch
  sys.path.insert(0,str(ROOT/'experiments/r65_neural_to_rule'))
  from model_v3 import QueryMarkedRGCN,collate_queries
  cfg=json.loads(Path(a.config).read_text());torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
  model=QueryMarkedRGCN(hidden=cfg['teacher']['width']);model.load_state_dict(torch.load(Path(a.teacher_dir)/'models'/f'rgcn_seed{a.seed}.pt',map_location='cpu',weights_only=True));model.eval()
  from experiments.r65_neural_to_rule.runtime import answer_queries
 count=0;queries=0
 with Path(a.confirmation).open() as f:
  for line in f:
   row=json.loads(line);qs=[(q['source'],q['relation'],q['target']) for q in row['queries']]
   if a.route=='student':answer_queries(row['edges'],rules,qs)
   else:
    with torch.no_grad():model(*collate_queries([row])[:-1])
   count+=1;queries+=len(qs)
 out={'route':a.route,'seed':a.seed,'clusters':count,'queries':queries,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'batch_size':1,'streaming_input':True,'weights_or_table_resident':True,'disk_and_process_startup_included_in_peak_rss':True}
 print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
