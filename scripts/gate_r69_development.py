#!/usr/bin/env python3
"""Frozen train-free adequacy gate for an R69 development cell."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--metrics',required=True);p.add_argument('--audit',required=True);p.add_argument('--output',required=True);a=p.parse_args();m=json.loads(Path(a.metrics).read_text());audit=json.loads(Path(a.audit).read_text());cfg=json.loads((ROOT/'experiments/r69_query_density/config.json').read_text());errs=[]
 if m.get('stage')!='development' or audit.get('status')!='PASS' or audit.get('data_sha256')!=m.get('data_sha256') or audit.get('program_seed')!=m.get('program_seed') or audit.get('query_count')!=m.get('query_count'):errs.append('development_data_audit')
 for seed in cfg['model_seeds']:
  cell=m.get('per_seed',{}).get(str(seed),{})
  for route in ('marker','mlp'):
   if float(cell.get(route,{}).get('accuracy',0))<cfg['criteria']['route_accuracy_min']:errs.append(f'inadequate:{seed}:{route}')
 dest=Path(a.output)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);out={'study_id':'R69','program_seed':m.get('program_seed'),'query_count':m.get('query_count'),'status':'PASS' if not errs else 'NOT_RUN_INADEQUATE','errors':errs,'metrics_sha256':sha(a.metrics),'audit_sha256':sha(a.audit),'route_accuracies':{s:{r:m['per_seed'][s][r]['accuracy'] for r in ('marker','mlp')} for s in m.get('per_seed',{})}}
 dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({k:out[k] for k in ['study_id','program_seed','query_count','status','errors']},sort_keys=True))
if __name__=='__main__':main()
