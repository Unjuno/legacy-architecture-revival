#!/usr/bin/env python3
"""Generate R70 training/development/confirmation data in isolated stages."""
import argparse, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT))
from experiments.r65_neural_to_rule.generate_data_v3 import make_rule_table, sample_cluster, one_step_closure
CFG=ROOT/'experiments/r70_new_program/config.json'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write_rows(path, rows):
    with Path(path).open('x') as f:
        for row in rows: f.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n')
def main():
    p=argparse.ArgumentParser(); p.add_argument('--stage',choices=['train','fit_development','development','confirmation'],required=True); p.add_argument('--program-seed',type=int,choices=[6803,6827,6841],required=True); p.add_argument('--output',required=True); p.add_argument('--query-count',type=int,choices=[8,128,256]); a=p.parse_args()
    cfg=json.loads(CFG.read_text()); out=Path(a.output)
    if out.exists() and any(out.iterdir()): raise FileExistsError(f'refusing to overwrite {out}')
    out.mkdir(parents=True,exist_ok=True); rules=make_rule_table(a.program_seed); rng=np.random.default_rng(a.program_seed*10+cfg['split_seed_offsets'][a.stage] if a.stage in ('train','fit_development') else a.program_seed*100+cfg['split_seed_offsets'][a.stage])
    if a.stage in ('train','fit_development'):
        if a.query_count not in (None,8): raise ValueError('train uses eight balanced queries')
        nrows=cfg['split_clusters'][a.stage]; lo,hi=cfg['train_entity_count_ranges_even_half_open'] if a.stage=='train' else cfg['fit_development_entity_count_ranges_even_half_open']; sizes=np.arange(lo,hi,2,dtype=int); rows=[]
        for i in range(nrows):
            row=sample_cluster(a.stage,f'r70_p{a.program_seed}_{a.stage}',i,int(rng.choice(sizes)),rng,rules)
            row['cluster_id']=f'r70_p{a.program_seed}_{a.stage}_{i:05d}'
            for qi,q in enumerate(row['queries']): q['query_id']=f"{row['cluster_id']}_q{qi:02d}"
            rows.append(row)
        dest=out/f'program_{a.program_seed}_{a.stage}.jsonl'; write_rows(dest,rows)
        if a.stage=='train':
            teacher_cfg=json.loads((ROOT/'experiments/r65_neural_to_rule/configuration_v3.json').read_text())
            teacher_cfg['oracle_program']['seed']=a.program_seed; teacher_cfg['teacher']['seeds']=cfg['teacher_seeds']
            teacher_cfg['splits']['train']={'clusters':nrows,'seed':a.program_seed*10+1,'entities_half_open':cfg['train_entity_count_ranges_even_half_open']}
            teacher_cfg['splits']['development']={'clusters':cfg['split_clusters']['fit_development'],'seed':a.program_seed*10+2,'entities_half_open':cfg['fit_development_entity_count_ranges_even_half_open']}
            teacher_cfg_path=out/'teacher_config.json'; teacher_cfg_path.write_text(json.dumps(teacher_cfg,indent=2,sort_keys=True)+'\n')
            oracle_rows=[{'body1':x,'body2':y,'head':h} for (x,y),h in sorted(rules.items())]
            oracle_file=out/'oracle_rule_table.json'; oracle_file.write_text(json.dumps({'rules':oracle_rows},indent=2,sort_keys=True)+'\n')
        else: teacher_cfg_path=None; oracle_file=None
        manifest={'study_id':'R70','stage':a.stage,'program_seed':a.program_seed,'clusters':len(rows),'queries_per_cluster':8,'seed':a.program_seed*10+cfg['split_seed_offsets'][a.stage],'rng':'PCG64','config_sha256':sha(CFG),'generator_sha256':sha(Path(__file__)),'source_generator_sha256':sha(ROOT/'experiments/r65_neural_to_rule/generate_data_v3.py'),'data_file':dest.name,'data_sha256':sha(dest),'oracle_rule_table_sha256':sha(oracle_file) if oracle_file else None,'teacher_config_sha256':sha(teacher_cfg_path) if teacher_cfg_path else None,'oracle_use':'audit-only; fitting and inference routes receive the JSONL data and trained artifacts, never this table'}
    else:
        if a.query_count not in (128,256): raise ValueError('dev/confirmation query count must be 128 or 256')
        stage=a.stage; count=cfg['split_clusters'][stage]; prefix=f'r70_p{a.program_seed}_{stage}'
        def make_row(qcount,index):
            sampled=sample_cluster(stage,prefix,index,62,rng,rules); entities=sampled['entities']; edges=sampled['edges']; closure=one_step_closure(edges,rules); each=qcount//8; queries=[]
            for head in range(4,8):
                positives=sorted((s,t) for s,r,t in closure if r==head and s!=t); positive_set=set(positives); negatives=[(s,t) for s in entities for t in entities if s!=t and (s,t) not in positive_set]
                if min(len(positives),len(negatives))<each: raise RuntimeError(f'infeasible query draw program={a.program_seed} stage={stage} Q={qcount} cluster={index} relation={head}')
                for label,pool in [('TRUE',positives),('FALSE',negatives)]:
                    for j in rng.choice(len(pool),size=each,replace=False):
                        s,t=pool[int(j)]; queries.append({'query_id':f'{prefix}_q{qcount}_{index:05d}_r{head}_{label}_{len(queries):03d}','source':s,'relation':head,'target':t,'answer':label})
            rng.shuffle(queries)
            return {'cluster_id':f'{prefix}_q{qcount}_{index:05d}','split':stage,'entities':entities,'edges':edges,'queries':queries}
        # Q streams are consumed in ascending order; a standalone Q=256 invocation replays Q=128 first.
        rows=[]
        for q in cfg['queries_per_cluster'][stage]:
            batch=[make_row(q,i) for i in range(count)]
            if q==a.query_count: rows=batch; break
        dest=out/f'program_{a.program_seed}_{stage}_q{a.query_count}.jsonl'; write_rows(dest,rows)
        manifest={'study_id':'R70','stage':stage,'program_seed':a.program_seed,'query_count':a.query_count,'clusters':len(rows),'entities_per_graph':62,'edges_per_graph':132,'seed':a.program_seed*100+cfg['split_seed_offsets'][stage],'rng':'PCG64','config_sha256':sha(CFG),'generator_sha256':sha(Path(__file__)),'source_generator_sha256':sha(ROOT/'experiments/r65_neural_to_rule/generate_data_v3.py'),'data_file':dest.name,'data_sha256':sha(dest),'oracle_rule_table_sha256':None,'oracle_use':'generation only; auditor recreates truth from registered program seed'}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n'); print(json.dumps(manifest,sort_keys=True))
if __name__=='__main__':
    try:
        main()
    except BaseException as exc:
        if isinstance(exc,SystemExit): raise
        try:
            ap=argparse.ArgumentParser(); ap.add_argument('--stage',required=True); ap.add_argument('--program-seed',type=int,required=True); ap.add_argument('--output',required=True); ap.add_argument('--query-count',type=int); args,_=ap.parse_known_args()
            out=Path(args.output); out.mkdir(parents=True,exist_ok=True); attempt=out/'attempts'; attempt.mkdir(exist_ok=True)
            stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'); dest=attempt/f'attempt_{stamp}.json'
            record={'study_id':'R70','stage':args.stage,'program_seed':args.program_seed,'query_count':args.query_count,'status':'GENERATION_FAILED','command':sys.argv,'exception_type':type(exc).__name__,'error':str(exc),'config_sha256':hashlib.sha256(CFG.read_bytes()).hexdigest(),'generator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'timestamp_utc':stamp}
            dest.write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
        except Exception:
            pass
        raise
