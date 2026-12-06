#!/usr/bin/env python3
"""Generate R67 train/dev corpora for all registered programs; never confirmation."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0,str(ROOT))
from experiments.r65_neural_to_rule.generate_data_v3 import make_rule_table, sample_cluster
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write_jsonl(p, rows):
    with Path(p).open('x') as f:
        for row in rows: f.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--config',default='experiments/r67_multi_program/config.json');ap.add_argument('--output',required=True);a=ap.parse_args()
    cfg=json.loads(Path(a.config).read_text());base=json.loads(Path(cfg['source_teacher_config']).read_text());out=Path(a.output)
    if out.exists() and any(out.iterdir()): raise FileExistsError(out)
    out.mkdir(parents=True,exist_ok=True); manifests=[]
    for pi,program_seed in enumerate(cfg['program_seeds']):
        root=out/f'program_{program_seed}'
        if root.exists(): raise FileExistsError(root)
        root.mkdir(parents=True); rules=make_rule_table(program_seed)
        program_cfg=json.loads(json.dumps(base));program_cfg['oracle_program']['seed']=program_seed
        for split in ('train','development'):
            program_cfg['splits'][split]['seed']=cfg['data_seeds'][str(program_seed)][split]
            program_cfg['splits'][split]['clusters']=cfg['split_clusters'][split]
            program_cfg['splits'][split]['entities_half_open']=cfg['entity_count_ranges_even_half_open'][split]
        program_cfg['splits']['confirmation_reserved']['seed']=cfg['data_seeds'][str(program_seed)]['confirmation']
        program_cfg['splits']['confirmation_reserved']['clusters']=cfg['split_clusters']['confirmation']
        program_cfg['splits']['confirmation_reserved']['entities_half_open']=cfg['entity_count_ranges_even_half_open']['confirmation']
        program_cfg['splits']['confirmation']=json.loads(json.dumps(program_cfg['splits']['confirmation_reserved']))
        program_config_path=root/'teacher_config.json';program_config_path.write_text(json.dumps(program_cfg,indent=2,sort_keys=True)+'\n')
        oracle={'rules':[{'body1':x,'body2':y,'head':h} for (x,y),h in sorted(rules.items())]}
        (root/'oracle_rule_table.json').write_text(json.dumps(oracle,indent=2,sort_keys=True)+'\n')
        split_meta={}
        for split in ('train','development'):
            spec=base['splits'][split];rng=np.random.default_rng(cfg['data_seeds'][str(program_seed)][split]);low,high=cfg['entity_count_ranges_even_half_open'][split];sizes=np.arange(low,high,2,dtype=int)
            prefix=f'r67p{program_seed}_{split[:2]}'
            rows=[]
            for i in range(cfg['split_clusters'][split]):
                row=sample_cluster(split,prefix,i,int(rng.choice(sizes)),rng,rules)
                row['cluster_id']=f'r67_p{program_seed}_{split}_{i:05d}'
                for qi,q in enumerate(row['queries']): q['query_id']=f"{row['cluster_id']}_q{qi:02d}"
                rows.append(row)
            dest=root/f'{split}.jsonl';write_jsonl(dest,rows)
            split_meta[split]={'path':dest.name,'clusters':len(rows),'sha256':sha(dest),'data_seed':cfg['data_seeds'][str(program_seed)][split]}
        manifests.append({'program_seed':program_seed,'program_config_sha256':sha(program_config_path),'splits':split_meta,'oracle_sha256':sha(root/'oracle_rule_table.json')})
    manifest={'study_id':'R67','stage':'development','config_sha256':sha(a.config),'source_teacher_config_sha256':sha(cfg['source_teacher_config']),'generator_sha256':sha(Path(__file__)),'source_generator_sha256':sha(ROOT/'experiments/r65_neural_to_rule/generate_data_v3.py'),'programs':manifests,'confirmation_generated':False,'oracle_policy':'auditor-only; prohibited to teacher, extraction and student'}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R67','programs':len(manifests),'status':'GENERATED_TRAIN_DEV'},sort_keys=True))
if __name__=='__main__':main()
