#!/usr/bin/env python3
"""Measure isolated route RSS while processing the entire audited R69 split."""
import argparse,hashlib,json,os,resource,sys
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r69_query_density'))
from routes import load_table,marker,load_mlp,mlp_predict
ART=ROOT/'results/r68_classical_mlp_h3_20261206_r1';CFG=ROOT/'experiments/r69_query_density/config.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--route',choices=['marker','mlp'],required=True);p.add_argument('--program-seed',type=int,required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--query-count',type=int,required=True);p.add_argument('--data',required=True);p.add_argument('--audit',required=True);a=p.parse_args();cfg=json.loads(CFG.read_text());data=Path(a.data);au=json.loads(Path(a.audit).read_text())
 if au.get('status')!='PASS' or au.get('data_sha256')!=sha(data) or au.get('program_seed')!=a.program_seed or au.get('query_count')!=a.query_count or au.get('stage')!='confirmation':raise RuntimeError('requires exact passing confirmation data audit')
 table=ART/f'extraction/program_{a.program_seed}/runtime_tables/rules_seed{a.seed}.json';mlpfile=ART/f'mlp/program_{a.program_seed}/models/mlp_seed{a.seed}.pt'
 if a.route=='marker':
  rules=load_table(table);artifact=table
 else:model=load_mlp(mlpfile);artifact=mlpfile
 clusters=queries=0
 with data.open() as f:
  for line in f:
   row=json.loads(line)
   if a.route=='marker':marker(row['edges'],row['queries'],rules)
   else:mlp_predict(row,model)
   clusters+=1;queries+=len(row['queries'])
 print(json.dumps({'study_id':'R69','stage':'confirmation','route':a.route,'program_seed':a.program_seed,'seed':a.seed,'query_count':a.query_count,'clusters':clusters,'queries':queries,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'artifact_bytes':artifact.stat().st_size,'artifact_sha256':sha(artifact),'data_sha256':sha(data),'imports_torch':('torch' in sys.modules),'imports_numpy':('numpy' in sys.modules),'artifact_loading_included':True,'energy':'NOT_MEASURED'},sort_keys=True))
if __name__=='__main__':main()
