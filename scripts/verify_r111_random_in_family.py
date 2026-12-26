#!/usr/bin/env python3
"""Independent structural/data audit for R111; never imports an experiment runner."""
import argparse, hashlib, importlib.util, json, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
vpath=ROOT/'scripts/verify_r110_family_generalization.py'
spec=importlib.util.spec_from_file_location('r110_audit_helpers',vpath)
audit=importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)
SEED=991203; SIZES=(4096,512,512)
def expected():
    selected=random.Random(SEED).sample(range(56014),sum(SIZES))
    return [set(selected[:4096]),set(selected[4096:4608]),set(selected[4608:])]
def main():
    p=argparse.ArgumentParser(); p.add_argument('--data',required=True); p.add_argument('--dev-results'); p.add_argument('--out',required=True); a=p.parse_args()
    data=json.loads(Path(a.data).read_text()); grammar=audit.enumerate_grammar()
    assert len(grammar)==56014 and data['catalog_size']==56014 and data['dataset_seed']==SEED
    exp=expected(); splits=[]
    if data['stage']=='development':
        for key, rows, indices in [('train',data.get('train',[]),exp[0]),('dev',data.get('dev',[]),exp[1])]:
            assert len(rows)==SIZES[0 if key=='train' else 1]
            got={r['catalog_index'] for r in rows}; assert got==indices
            for row in rows: validate_any(row,data['words'])
            splits.append(got)
    if data['stage']=='test':
        rows=data['rows']; assert len(rows)==512 and {r['catalog_index'] for r in rows}==exp[2]
        for row in rows: validate_any(row,data['words'])
        splits.append({r['catalog_index'] for r in rows})
    assert (len(splits)<2 or not (splits[0]&splits[1])) and (len(splits)<3 or not (splits[2]&(splits[0]|splits[1])))
    report={'status':'PASS_R111_DATA_AUDIT','grammar_size':len(grammar),'split_counts':[len(x) for x in splits],
            'disjoint_targets':True,'all_rows_match_independent_grammar':True,'test_present':data['stage']=='test'}
    if a.dev_results:
        assert data['stage']=='development'
        packed,full=audit.make_bitsets(grammar,data['words'])
        report['model_output_audit']=audit.audit_results(a.dev_results,data['dev'],data['words'],grammar,packed,full)
    Path(a.out).write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
def validate_any(row,words):
    target=(tuple(row['target']['transitions']),row['target']['accept_mask'])
    assert audit.bfs_canonical(target[0])==target[0] and audit.is_minimal(*target)
    loops=sum(target[0][2*s+c]==s for s in range(4) for c in range(2))
    assert row['self_loops']==loops
    obs=row['observations']; assert len(obs)==24 and len({q for q,_ in obs})==24
    assert all(audit.accepts(*target,words[q])==y for q,y in obs)
if __name__=='__main__': main()
