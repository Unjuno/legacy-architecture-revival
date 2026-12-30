#!/usr/bin/env python3
"""Measure R67 isolated full-confirmation RSS; no oracle access."""
import argparse,hashlib,json,os,resource,sys
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r67_multi_program'))
from runtime import answer_queries
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--route',choices=['teacher','student'],required=True);p.add_argument('--program-seed',type=int,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--data',required=True);p.add_argument('--data-audit',required=True);p.add_argument('--teacher-dir',required=True);p.add_argument('--runtime-table-dir',required=True);p.add_argument('--config',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());audit=json.loads(Path(a.data_audit).read_text());data=Path(a.data)
 if audit.get('status')!='PASS' or audit.get('data_hashes',{}).get(str(a.program_seed),{}).get('confirmation')!=sha(data):raise RuntimeError('memory diagnostic requires independently audited data')
 if a.route=='teacher':
  import torch
  from model_v1 import QueryMarkedRGCN,collate_queries
  torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
  artifact=Path(a.teacher_dir)/'models'/f'rgcn_seed{a.seed}.pt';model=QueryMarkedRGCN(hidden=cfg['teacher']['width']);model.load_state_dict(torch.load(artifact,map_location='cpu',weights_only=True));model.eval();artifact_hash=sha(artifact)
 else:
  artifact=Path(a.runtime_table_dir)/f'rules_seed{a.seed}.json';rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in json.loads(artifact.read_text())];artifact_hash=sha(artifact)
 nqueries=0;clusters=0
 with data.open() as handle:
  for line in handle:
   row=json.loads(line)
   if a.route=='teacher':
    with torch.no_grad():model(*collate_queries([row])[:-1])
   else:answer_queries(row['edges'],rules,[(q['source'],q['relation'],q['target']) for q in row['queries']])
   nqueries+=len(row['queries']);clusters+=1
 print(json.dumps({'study_id':'R67','route':a.route,'program_seed':a.program_seed,'seed':a.seed,'clusters':clusters,'queries':nqueries,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'artifact_loading_included':True,'artifact_sha256':artifact_hash,'data_sha256':sha(data),'energy':'NOT_MEASURED'},sort_keys=True))
if __name__=='__main__':main()
