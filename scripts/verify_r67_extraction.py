#!/usr/bin/env python3
"""Independent audit of R67's compiled table against auditor-only oracle metadata."""
import argparse,collections,hashlib,json
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--data-dir',required=True);p.add_argument('--program-seed',type=int,required=True);p.add_argument('--teacher-dir',required=True);p.add_argument('--config',required=True);p.add_argument('--extraction',required=True);p.add_argument('--runtime-table-dir',required=True);p.add_argument('--report',required=True);a=p.parse_args();base=Path(a.data_dir)/f'program_{a.program_seed}';oracle=json.loads((base/'oracle_rule_table.json').read_text());expected=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in oracle['rules']];ex=json.loads(Path(a.extraction).read_text());cfg=json.loads(Path(a.config).read_text());errs=[]
 if cfg['oracle_program']['seed']!=a.program_seed or ex.get('config_sha256')!=sha(a.config):errs.append('program_config_mismatch')
 if ex.get('teacher_training_sha256')!=sha(Path(a.teacher_dir)/'teacher_training.json'):errs.append('teacher_training_hash')
 if set(ex.get('seeds',{}))!={str(x) for x in cfg['teacher']['seeds']}:errs.append('teacher_seed_coverage')
 for seed in cfg['teacher']['seeds']:
  item=ex.get('seeds',{}).get(str(seed),{});rows=item.get('rules',[]);rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in rows];
  if len(rules)!=16 or rules!=expected:errs.append(f'table_mismatch:{seed}')
  if len(item.get('probe_logits',[]))!=4 or any(len(x)!=4 for x in item.get('probe_logits',[])) or any(len(y)!=4 for x in item.get('probe_logits',[]) for y in x):errs.append(f'probe_shape:{seed}')
  if collections.Counter(x[2] for x in rules)!={4:4,5:4,6:4,7:4}:errs.append(f'head_balance:{seed}')
  logits=item.get('probe_logits',[])
  if len(logits)==4 and all(len(row)==4 for row in logits) and all(len(cell)==4 for row in logits for cell in row):
   replay=[(a,b,4+max(range(4),key=lambda k:logits[a][b][k])) for a in range(4) for b in range(4)]
   if replay!=rules:errs.append(f'compiler_replay:{seed}')
  runtime_file=Path(a.runtime_table_dir)/f'rules_seed{seed}.json';runtime_rows=json.loads(runtime_file.read_text());runtime_rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in runtime_rows]
  if runtime_rules!=expected or item.get('runtime_table_sha256')!=sha(runtime_file) or item.get('runtime_table_bytes')!=runtime_file.stat().st_size:errs.append(f'runtime_table:{seed}')
 out={'study_id':'R67','program_seed':a.program_seed,'status':'PASS' if not errs else 'FAIL','errors':len(errs),'first_errors':errs[:100],'oracle_sha256':sha(base/'oracle_rule_table.json'),'extraction_sha256':sha(a.extraction),'runtime_table_sha256':{str(s):sha(Path(a.runtime_table_dir)/f'rules_seed{s}.json') for s in cfg['teacher']['seeds']},'config_sha256':sha(a.config),'teacher_training_sha256':sha(Path(a.teacher_dir)/'teacher_training.json')};rp=Path(a.report)
 if rp.exists():raise FileExistsError(rp)
 rp.parent.mkdir(parents=True,exist_ok=True);rp.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
 if errs:raise SystemExit(1)
if __name__=='__main__':main()
