#!/usr/bin/env python3
"""Verify a seed's probe-compiled rules against audit-only R70 program metadata."""
import argparse, collections, hashlib, json
from pathlib import Path
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--program-dir',required=True);p.add_argument('--teacher-dir',required=True);p.add_argument('--config',required=True);p.add_argument('--extraction',required=True);p.add_argument('--runtime-table-dir',required=True);p.add_argument('--program-seed',type=int,required=True);p.add_argument('--report',required=True);a=p.parse_args()
 base=Path(a.program_dir); expected=json.loads((base/'oracle_rule_table.json').read_text())['rules']; expected=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in expected]; ex=json.loads(Path(a.extraction).read_text()); cfg=json.loads(Path(a.config).read_text()); errors=[]
 if cfg['oracle_program']['seed']!=a.program_seed or ex.get('config_sha256')!=sha(a.config): errors.append('program_config_mismatch')
 if ex.get('teacher_training_sha256')!=sha(Path(a.teacher_dir)/'teacher_training.json'): errors.append('teacher_training_hash')
 if set(ex.get('seeds',{}))!={str(s) for s in cfg['teacher']['seeds']}: errors.append('seed_coverage')
 for seed in cfg['teacher']['seeds']:
  item=ex.get('seeds',{}).get(str(seed),{}); rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in item.get('rules',[])]; table=Path(a.runtime_table_dir)/f'rules_seed{seed}.json'; runtime=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in json.loads(table.read_text())]
  if rules!=expected or len(rules)!=16: errors.append(f'oracle_mismatch:{seed}')
  if runtime!=expected or item.get('runtime_table_sha256')!=sha(table): errors.append(f'runtime_table_mismatch:{seed}')
  if collections.Counter(h for _,_,h in rules)!={4:4,5:4,6:4,7:4}: errors.append(f'head_balance:{seed}')
 out={'study_id':'R70','program_seed':a.program_seed,'status':'PASS' if not errors else 'FAIL','errors':errors,'extraction_sha256':sha(a.extraction),'oracle_sha256':sha(base/'oracle_rule_table.json'),'teacher_training_sha256':sha(Path(a.teacher_dir)/'teacher_training.json'),'config_sha256':sha(a.config)}
 dest=Path(a.report)
 if dest.exists(): raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n'); print(json.dumps({'study_id':'R70','program_seed':a.program_seed,'status':out['status'],'errors':len(errors)},sort_keys=True))
 if errors: raise SystemExit(1)
if __name__=='__main__':main()
