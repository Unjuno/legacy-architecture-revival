#!/usr/bin/env python3
"""Check R66b's registered hidden-program seed against frozen R65 extracted tables."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def compile_seed(seed):
    rng=np.random.default_rng(seed);pairs=[(a,b) for a in range(4) for b in range(4)];order=rng.permutation(16)
    return {pairs[int(j)]:4+i//4 for i,j in enumerate(order)}
def main():
    p=argparse.ArgumentParser();p.add_argument('--config',default='experiments/r65_neural_to_rule/r66b_scale_config.json');p.add_argument('--extraction',default='results/r65_neural_to_rule_h2_20261206_r3/extraction/extracted_rules.json');p.add_argument('--output',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());ext=json.loads(Path(a.extraction).read_text());oracle=compile_seed(cfg['hidden_program_seed']);errors=[]
    if cfg['hidden_program_seed']!=cfg['teacher_program_seed']:errors.append('teacher_program_seed_mismatch')
    if sha(a.extraction)!=cfg['extracted_rules_sha256']:errors.append('extraction_hash_mismatch')
    for seed in cfg['teacher_seeds']:
        got={(int(x['body1']),int(x['body2'])):int(x['head']) for x in ext['seeds'][str(seed)]['rules']}
        if got!=oracle:errors.append(f'oracle_table_mismatch:{seed}')
    out={'study_id':'R66b','status':'PASS' if not errors else 'FAIL','hidden_program_seed':cfg['hidden_program_seed'],'teacher_program_seed':cfg['teacher_program_seed'],'teacher_seeds':cfg['teacher_seeds'],'extraction_sha256':sha(a.extraction),'config_sha256':sha(a.config),'errors':errors,'source_sha256':sha(Path(__file__))};report=Path(a.output)
    if report.exists():raise FileExistsError(f'refusing to overwrite preflight: {report}')
    report.parent.mkdir(parents=True,exist_ok=True);report.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
    if errors:raise SystemExit(1)
if __name__=='__main__':main()
