#!/usr/bin/env python3
"""Independent structural/closure audit for R68 train/dev data."""
import argparse,collections,hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0,str(ROOT))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x]
def closure(edges,rules):
    by=collections.defaultdict(set)
    for s,r,t in edges:by[(s,int(r))].add(t)
    out=set()
    for s,r1,m in edges:
        for (a,b),h in rules.items():
            if int(r1)==a:
                for t in by[(m,b)]:out.add((s,h,t))
    return out
def expected_rule_table(seed):
    rng=np.random.default_rng(seed);pairs=[(left,right) for left in range(4) for right in range(4)];order=rng.permutation(16)
    return {pairs[int(order[i])]:4+i//4 for i in range(16)}
def main():
    p=argparse.ArgumentParser();p.add_argument('--config',default='experiments/r68_classical_mlp/config.json');p.add_argument('--data-dir',required=True);p.add_argument('--report',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());root=Path(a.data_dir);manifest=json.loads((root/'manifest.json').read_text());errs=[];seen_clusters=set();seen_queries=set();entities_by_split=collections.defaultdict(set);entity_owner={};program_tables={}
    if manifest.get('study_id')!='R68' or manifest.get('stage')!='development' or manifest.get('config_sha256')!=sha(a.config) or manifest.get('source_teacher_config_sha256')!=sha(cfg['source_teacher_config']) or manifest.get('generator_sha256')!=sha('experiments/r68_classical_mlp/generate_development.py') or manifest.get('source_generator_sha256')!=sha(ROOT/'experiments/r65_neural_to_rule/generate_data_v3.py') or manifest.get('confirmation_generated') is not False:errs.append('manifest_identity')
    if [int(x['program_seed']) for x in manifest.get('programs',[])]!=cfg['program_seeds']:errs.append('program_coverage')
    for program_seed in cfg['program_seeds']:
        pr=root/f'program_{program_seed}'; table_json=json.loads((pr/'oracle_rule_table.json').read_text());rules={(int(x['body1']),int(x['body2'])):int(x['head']) for x in table_json['rules']}; expected=expected_rule_table(program_seed)
        listed=next((z for z in manifest.get('programs',[]) if int(z.get('program_seed',-1))==program_seed),{})
        program_cfg=json.loads((pr/'teacher_config.json').read_text())
        if listed.get('program_config_sha256')!=sha(pr/'teacher_config.json'):errs.append(f'program_config_hash:{program_seed}')
        if int(program_cfg['oracle_program']['seed'])!=program_seed:errs.append(f'program_config_seed:{program_seed}')
        for split in ('train','development'):
            if int(program_cfg['splits'][split]['seed'])!=cfg['data_seeds'][str(program_seed)][split]:errs.append(f'program_data_seed:{program_seed}:{split}')
        if listed.get('oracle_sha256')!=sha(pr/'oracle_rule_table.json'):errs.append(f'oracle_hash:{program_seed}')
        if rules!=expected or len(rules)!=16 or collections.Counter(rules.values())!={4:4,5:4,6:4,7:4}:errs.append(f'rule_table:{program_seed}')
        program_tables[program_seed]=rules
        for split in ('train','development'):
            rows=read(pr/f'{split}.jsonl'); expected_n=cfg['split_clusters'][split]
            if len(rows)!=expected_n:errs.append(f'row_count:{program_seed}:{split}')
            if not rows:continue
            size_lo,size_hi=cfg['entity_count_ranges_even_half_open'][split]
            for i,row in enumerate(rows):
                cid=row['cluster_id'];
                if cid in seen_clusters:errs.append(f'duplicate_cluster:{cid}')
                seen_clusters.add(cid); ents=row['entities'];es=set(ents)
                if row.get('split')!=split:errs.append(f'split_label:{cid}')
                if len(es)!=len(ents) or not all(size_lo<=len(ents)<size_hi and len(ents)%2==0 for _ in [0]):errs.append(f'entity_count:{cid}')
                if not cid.startswith(f'r68_p{program_seed}_{split}_') or any(not x.startswith(f'r68p{program_seed}_{split[:2]}_') for x in ents):errs.append(f'entity_namespace:{cid}')
                for ent in es:
                    if ent in entity_owner:errs.append(f'entity_reused:{ent}')
                    entity_owner[ent]=(program_seed,split,cid)
                entities_by_split[split].update(es)
                edges=[tuple(e) for e in row['edges']]; q=row['queries']
                if len(edges)!=2*len(ents)+8 or len(set(edges))!=len(edges) or len(q)!=8:errs.append(f'shape:{cid}')
                if any(not (0<=int(e[1])<4) or e[0] not in es or e[2] not in es for e in edges):errs.append(f'edge_schema:{cid}')
                truth=closure(edges,rules);counts=collections.Counter((int(x['relation']),x['answer']) for x in q)
                if counts!={(h,'TRUE'):1 for h in range(4,8)}|{(h,'FALSE'):1 for h in range(4,8)}:errs.append(f'query_balance:{cid}')
                for x in q:
                    if x['query_id'] in seen_queries:errs.append(f'duplicate_query:{x["query_id"]}')
                    seen_queries.add(x['query_id'])
                    actual=(x['source'],int(x['relation']),x['target']) in truth
                    if (x['answer']=='TRUE')!=actual:errs.append(f'label:{cid}:{x.get("query_id")}')
                    if not x['query_id'].startswith(cid+'_q'):errs.append(f'query_id:{cid}')
                    if x['source'] not in es or x['target'] not in es or x['source']==x['target'] or int(x['relation']) not in range(4,8) or x['answer'] not in ('TRUE','FALSE'):errs.append(f'query_schema:{cid}')
            if listed.get('splits',{}).get(split,{}).get('sha256')!=sha(pr/f'{split}.jsonl'):errs.append(f'hash:{program_seed}:{split}')
    if entities_by_split['train'] & entities_by_split['development']:errs.append('train_dev_entity_overlap')
    for aseed,ta in program_tables.items():
        for bseed,tb in program_tables.items():
            if aseed<bseed and ta==tb:errs.append(f'duplicate_program:{aseed}:{bseed}')
    data_hashes={str(seed):{split:sha(root/f'program_{seed}'/f'{split}.jsonl') for split in ('train','development')} for seed in cfg['program_seeds']}
    out={'study_id':'R68','status':'PASS' if not errs else 'FAIL','errors':len(errs),'first_errors':errs[:100],'programs':len(program_tables),'train_dev_clusters':{s:sum(int(x['splits'][s]['clusters']) for x in manifest['programs']) for s in ('train','development')},'split_entity_overlap':len(entities_by_split['train']&entities_by_split['development']),'data_hashes':data_hashes,'config_sha256':sha(a.config),'manifest_sha256':sha(root/'manifest.json')};rp=Path(a.report)
    if rp.exists():raise FileExistsError(rp)
    rp.parent.mkdir(parents=True,exist_ok=True);rp.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
    if errs:raise SystemExit(1)
if __name__=='__main__':main()
