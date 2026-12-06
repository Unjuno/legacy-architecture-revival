#!/usr/bin/env python3
"""Measure isolated route RSS over the N=1024 subset, loading fixed artifacts first."""
import argparse,hashlib,json,os,resource,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--route',choices=['teacher','student'],required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--data',required=True);p.add_argument('--config',default='experiments/r65_neural_to_rule/r66b_scale_config.json');p.add_argument('--teacher-dir',default='results/r65_neural_to_rule_h2_20261206_r3/teacher');p.add_argument('--extraction',default='results/r65_neural_to_rule_h2_20261206_r3/extraction/extracted_rules.json');a=p.parse_args();cfg=json.loads(Path(a.config).read_text())
 for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
 if a.route=='teacher':
  checkpoint=Path(a.teacher_dir)/'models'/f'rgcn_seed{a.seed}.pt'
  if sha(checkpoint)!=cfg['teacher_checkpoint_sha256'][str(a.seed)]:raise RuntimeError('teacher checkpoint hash mismatch')
  import torch;sys.path.insert(0,str(ROOT/'experiments/r65_neural_to_rule'));from model_v3 import QueryMarkedRGCN,collate_queries
  torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);model=QueryMarkedRGCN(hidden=64);model.load_state_dict(torch.load(checkpoint,map_location='cpu',weights_only=True));model.eval()
 else:
  if sha(a.extraction)!=cfg['extracted_rules_sha256']:raise RuntimeError('rule-table extraction hash mismatch')
  from experiments.r65_neural_to_rule.runtime import answer_queries
  ext=json.loads(Path(a.extraction).read_text());rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in ext['seeds'][str(a.seed)]['rules']]
 count=0;queries=0
 with Path(a.data).open() as f:
  for line in f:
   row=json.loads(line)
   if len(row['entities'])!=1024:continue
   if a.route=='teacher':
    with torch.no_grad():model(*collate_queries([row])[:-1])
   else:answer_queries(row['edges'],rules,[(q['source'],q['relation'],q['target']) for q in row['queries']])
   count+=1;queries+=len(row['queries'])
 print(json.dumps({'study_id':'R66b','route':a.route,'seed':a.seed,'entity_count':1024,'clusters':count,'queries':queries,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'streaming_subset':True,'artifact_loading_included':True,'artifact_sha256':sha(checkpoint) if a.route=='teacher' else cfg['extracted_rules_sha256'],'energy':'NOT_MEASURED'},sort_keys=True))
if __name__=='__main__':main()
