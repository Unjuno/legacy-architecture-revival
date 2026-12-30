#!/usr/bin/env python3
"""R70 route-specific isolated RSS over the audited confirmation split."""
import argparse,hashlib,json,os,resource,sys
from pathlib import Path
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r68_classical_mlp'))
from runtime import answer_queries

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--route',choices=['teacher','marker','mlp'],required=True);p.add_argument('--program-seed',type=int,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--data',required=True);p.add_argument('--data-audit',required=True);p.add_argument('--teacher-dir',required=True);p.add_argument('--mlp-dir',required=True);p.add_argument('--runtime-table-dir',required=True);p.add_argument('--config',required=True);p.add_argument('--teacher-config',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());audit=json.loads(Path(a.data_audit).read_text());data=Path(a.data)
 if audit.get('status')!='PASS' or audit.get('study_id')!='R70' or audit.get('program_seed')!=a.program_seed or audit.get('data_sha256')!=sha(data):raise RuntimeError('requires exact audited confirmation data')
 if a.route=='teacher':
  import torch
  from model_v1 import QueryMarkedRGCN,collate_queries
  tcfg=json.loads(Path(a.teacher_config).read_text());torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);artifact=Path(a.teacher_dir)/'models'/f'rgcn_seed{a.seed}.pt';model=QueryMarkedRGCN(hidden=tcfg['teacher']['width']);model.load_state_dict(torch.load(artifact,map_location='cpu',weights_only=True));model.eval();ah=sha(artifact)
 elif a.route=='marker':
  artifact=Path(a.runtime_table_dir)/f'rules_seed{a.seed}.json';rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in json.loads(artifact.read_text())];ah=sha(artifact)
 else:
  import torch
  from model import PathQueryMLP
  from path_features import row_features
  torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);artifact=Path(a.mlp_dir)/'models'/f'mlp_seed{a.seed}.pt';model=PathQueryMLP(cfg['mlp']['hidden_width']);model.load_state_dict(torch.load(artifact,map_location='cpu',weights_only=True));model.eval();ah=sha(artifact)
 clusters=queries=0
 with data.open() as f:
  for line in f:
   row=json.loads(line)
   if a.route=='teacher':
    with torch.no_grad():model(*collate_queries([row])[:-1])
   elif a.route=='marker':answer_queries(row['edges'],rules,[(q['source'],q['relation'],q['target']) for q in row['queries']])
   else:
    with torch.no_grad():model(torch.from_numpy(row_features(row)))
   clusters+=1;queries+=len(row['queries'])
 print(json.dumps({'study_id':'R70','route':a.route,'program_seed':a.program_seed,'seed':a.seed,'clusters':clusters,'queries':queries,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'artifact_loading_included':True,'artifact_sha256':ah,'data_sha256':sha(data),'energy':'NOT_MEASURED'},sort_keys=True))
if __name__=='__main__':main()
