#!/usr/bin/env python3
"""Generate confirmation only for programs whose committed dev gates pass."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0,str(ROOT))
from experiments.r65_neural_to_rule.generate_data_v3 import make_rule_table,sample_cluster
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',default='experiments/r67_multi_program/config.json');p.add_argument('--development-data',required=True);p.add_argument('--dev-gates',nargs='+',required=True);p.add_argument('--output',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());devroot=Path(a.development_data);gates=[(Path(x),json.loads(Path(x).read_text())) for x in a.dev_gates];eligible={int(g['program_seed']) for _,g in gates if g.get('study_id')=='R67' and g.get('status')=='PASS_DEV_GATE' and g.get('confirmation_authorized') is True}
 if len(gates)!=len(cfg['program_seeds']) or {int(g['program_seed']) for _,g in gates}!=set(cfg['program_seeds']):raise RuntimeError('one frozen development-gate report is required per program')
 out=Path(a.output)
 if out.exists() and any(out.iterdir()):raise FileExistsError(out)
 if not eligible:raise RuntimeError('no program passed the frozen development gate')
 out.mkdir(parents=True,exist_ok=True);programs=[]
 for ps in cfg['program_seeds']:
  if ps not in eligible:continue
  root=out/f'program_{ps}';root.mkdir();program_cfg=devroot/f'program_{ps}'/'teacher_config.json';rules=make_rule_table(ps);rng=np.random.default_rng(cfg['data_seeds'][str(ps)]['confirmation']);lo,hi=cfg['entity_count_ranges_even_half_open']['confirmation'];sizes=np.arange(lo,hi,2,dtype=int);rows=[]
  for i in range(cfg['split_clusters']['confirmation']):
   row=sample_cluster('confirmation',f'r67p{ps}_co',i,int(rng.choice(sizes)),rng,rules);row['cluster_id']=f'r67_p{ps}_confirmation_{i:05d}'
   for qi,q in enumerate(row['queries']):q['query_id']=f"{row['cluster_id']}_q{qi:02d}"
   rows.append(row)
  data=root/'confirmation.jsonl'
  with data.open('x') as f:
   for row in rows:f.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n')
  oracle=root/'oracle_rule_table.json';oracle.write_text(json.dumps({'rules':[{'body1':x,'body2':y,'head':h} for (x,y),h in sorted(rules.items())]},indent=2,sort_keys=True)+'\n')
  programs.append({'program_seed':ps,'data_sha256':sha(data),'clusters':len(rows),'oracle_sha256':sha(oracle),'program_config_sha256':sha(program_cfg)})
 manifest={'study_id':'R67','stage':'confirmation','config_sha256':sha(a.config),'generator_sha256':sha(Path(__file__)),'development_gate_sha256':{str(g['program_seed']):sha(path) for path,g in gates},'eligible_programs':sorted(eligible),'ineligible_programs':sorted(set(cfg['program_seeds'])-eligible),'programs':programs,'warning':'oracle tables are auditor-only'};(out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R67','eligible_programs':sorted(eligible),'status':'CONFIRMATION_GENERATED'},sort_keys=True))
if __name__=='__main__':main()
