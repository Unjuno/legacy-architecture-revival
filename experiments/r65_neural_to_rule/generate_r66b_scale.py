#!/usr/bin/env python3
"""Generate R66b graph-size screen inputs; uses rejection sampling, never O(N^2) candidates."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def make_rules(seed):
    rng=np.random.default_rng(seed)
    pairs=[(a,b) for a in range(4) for b in range(4)]
    order=rng.permutation(16)
    return {pairs[int(j)]:4+i//4 for i,j in enumerate(order)}

def closure(edges,rules):
    by_source={}
    for s,r,t in edges: by_source.setdefault((s,r),[]).append(t)
    out=set()
    for s,r1,m in edges:
        for r2 in range(4):
            for t in by_source.get((m,r2),()): out.add((s,rules[(r1,r2)],t))
    return out

def sample_rows(cfg):
    program=make_rules(cfg['hidden_program_seed']); spec=cfg['rows_per_size']; rng=np.random.default_rng(cfg['data_seed']); idx=0
    for n in cfg['entity_counts']:
        for _ in range(spec):
            cid=f"{cfg['cluster_id_prefix']}{idx:04d}_n{n}"; ents=[f"{cfg['entity_prefix']}{idx:04d}_{j:04d}" for j in range(n)]; witness_nodes=rng.permutation(n)[:12]; edges=set();witnesses=[]
            for head in range(4,8):
                pairs=[p for p,h in program.items() if h==head]; r1,r2=pairs[int(rng.integers(len(pairs)))]; k=(head-4)*3
                s,m,t=(ents[int(z)] for z in witness_nodes[k:k+3]); edges.add((s,r1,m)); edges.add((m,r2,t));witnesses.append({'source':s,'body1':r1,'middle':m,'body2':r2,'target':t,'head':head})
            for rel in range(4):
                need=n//2; added=0
                while added<need:
                    si,ti=map(int,rng.integers(0,n,size=2))
                    if si==ti: continue
                    edge=(ents[si],rel,ents[ti])
                    if edge in edges: continue
                    edges.add(edge);added+=1
            truth=closure(edges,program); queries=[]
            for rel in range(4,8):
                positives=[(s,r,t) for s,r,t in truth if r==rel and s!=t]
                if not positives: raise RuntimeError(f"missing witness {cid} {rel}")
                pos=positives[int(rng.integers(len(positives)))]; queries.append({'query_id':f'{cid}_q{rel}_t','source':pos[0],'relation':rel,'target':pos[2],'answer':'TRUE'})
                while True:
                    si,ti=map(int,rng.integers(0,n,size=2))
                    if si==ti: continue
                    neg=(ents[si],rel,ents[ti])
                    if neg not in truth: break
                queries.append({'query_id':f'{cid}_q{rel}_f','source':neg[0],'relation':rel,'target':neg[2],'answer':'FALSE'})
            rng.shuffle(queries); edge_list=[list(e) for e in edges];rng.shuffle(edge_list)
            yield {'cluster_id':cid,'split':'scale','entities':ents,'edges':edge_list,'queries':queries,'witnesses':witnesses}
            idx+=1

def main():
    p=argparse.ArgumentParser();p.add_argument('--config',default='experiments/r65_neural_to_rule/r66b_scale_config.json');p.add_argument('--output',required=True);a=p.parse_args(); cfg=json.loads(Path(a.config).read_text()); out=Path(a.output)
    if out.exists() and any(out.iterdir()): raise FileExistsError(f'refusing overwrite: {out}')
    out.mkdir(parents=True,exist_ok=True); data=out/'scale.jsonl'; oracle=out/'oracle_rule_table.json'; rules=make_rules(cfg['hidden_program_seed'])
    oracle.write_text(json.dumps({'rules':[{'body1':x,'body2':y,'head':h} for (x,y),h in sorted(rules.items())]},indent=2,sort_keys=True)+'\n')
    with data.open('x') as f:
        for row in sample_rows(cfg): f.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n')
    manifest={'study_id':cfg['study_id'],'stage':'scale_data','config_sha256':sha(a.config),'generator_sha256':sha(Path(__file__)),'data_sha256':sha(data),'oracle_sha256':sha(oracle),'rows':cfg['rows_per_size']*len(cfg['entity_counts']),'entity_counts':cfg['entity_counts'],'data_seed':cfg['data_seed'],'hidden_program_seed':cfg['hidden_program_seed'],'entity_prefix':cfg['entity_prefix'],'cluster_id_prefix':cfg['cluster_id_prefix']}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n'); print(json.dumps(manifest,sort_keys=True))
if __name__=='__main__': main()
