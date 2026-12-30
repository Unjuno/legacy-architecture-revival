#!/usr/bin/env python3
"""Generate one frozen R69 split; confirmation generation is explicitly staged."""
import argparse, hashlib, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.r65_neural_to_rule.generate_data_v3 import make_rule_table, sample_cluster, one_step_closure

CFG = ROOT / 'experiments/r69_query_density/config.json'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write_rows(path, rows):
    with Path(path).open('x') as f:
        for row in rows: f.write(json.dumps(row, sort_keys=True, separators=(',', ':'))+'\n')
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--stage',choices=['development','confirmation'],required=True); ap.add_argument('--program-seed',type=int,choices=[6713,6733,6761],required=True); ap.add_argument('--query-count',type=int,choices=[8,32,128,256],required=True); ap.add_argument('--output',required=True); a=ap.parse_args()
    cfg=json.loads(CFG.read_text()); out=Path(a.output)
    if out.exists() and any(out.iterdir()): raise FileExistsError(f'refusing to overwrite {out}')
    out.mkdir(parents=True,exist_ok=True)
    count=cfg['clusters'][a.stage]; rng=np.random.default_rng(a.program_seed*100+cfg['split_seed_offsets'][a.stage]); rules=make_rule_table(a.program_seed); rows=[]
    def make_row(qcount,index):
        per_polarity=qcount//8; prefix=f"r69_p{a.program_seed}_{a.stage}_q{qcount}"
        sampled=sample_cluster(f'r69_{a.stage}',prefix,index,62,rng,rules)
        edges=sampled['edges']; entities=sampled['entities']; closure=one_step_closure(edges,rules); queries=[]
        for head in range(4,8):
            positives=sorted((s,t) for s,r,t in closure if r==head and s!=t); positive_set=set(positives)
            negatives=[(s,t) for s in entities for t in entities if s!=t and (s,t) not in positive_set]
            if len(positives)<per_polarity or len(negatives)<per_polarity:
                raise RuntimeError(f'infeasible registered draw; preserve split failure (program={a.program_seed},stage={a.stage},Q={qcount},cluster={index},head={head},positive_pool={len(positives)},negative_pool={len(negatives)},required={per_polarity})')
            for label,pool in [('TRUE',positives),('FALSE',negatives)]:
                chosen=rng.choice(len(pool),size=per_polarity,replace=False)
                for j in chosen:
                    s,t=pool[int(j)]; queries.append({'query_id':f"{prefix}_{index:05d}_r{head}_q{len(queries):03d}",'source':s,'relation':head,'target':t,'answer':label})
        rng.shuffle(queries)
        return {'cluster_id':f'{prefix}_{index:05d}','split':a.stage,'entities':entities,'edges':edges,'queries':queries}
    # Each separately invokable Q level replays the registered stream from Q=8 upward.
    # Discard preceding levels only after fully consuming graph and balanced-query draws.
    attempted_rows=0
    try:
        for prior_q in cfg['query_counts']:
            if prior_q==a.query_count: break
            for i in range(count): make_row(prior_q,i); attempted_rows+=1
        for i in range(count): rows.append(make_row(a.query_count,i)); attempted_rows+=1
    except Exception as exc:
        attempt={'study_id':'R69','stage':a.stage,'program_seed':a.program_seed,'query_count':a.query_count,'seed':a.program_seed*100+cfg['split_seed_offsets'][a.stage],'attempted_graphs_in_stream':attempted_rows,'status':'GENERATION_FAILED','exception_type':type(exc).__name__,'error':str(exc),'config_sha256':sha(CFG),'generator_sha256':sha(Path(__file__))}
        (out/'attempt.json').write_text(json.dumps(attempt,indent=2,sort_keys=True)+'\n')
        raise
    dest=out/f'program_{a.program_seed}_q{a.query_count}.jsonl'; write_rows(dest,rows)
    manifest={'study_id':'R69','stage':a.stage,'program_seed':a.program_seed,'query_count':a.query_count,'clusters':len(rows),'entities_per_graph':62,'edges_per_graph':132,'seed':a.program_seed*100+cfg['split_seed_offsets'][a.stage],'rng':'PCG64','config_sha256':sha(CFG),'generator_sha256':sha(Path(__file__)),'data_file':dest.name,'data_sha256':sha(dest),'oracle_table_sha256':None,'note':'The generator uses the program definition to create labels. The inference routes receive only edges, query pairs, and frozen R68 artifacts.'}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n'); print(json.dumps(manifest,sort_keys=True))
if __name__=='__main__': main()
