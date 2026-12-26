#!/usr/bin/env python3
"""Independent verifier for post-hoc R112 continuation outputs; no model is loaded."""
import argparse, hashlib, json
from pathlib import Path
import importlib.util
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('independent_dfa_audit',ROOT/'scripts/verify_r110_family_generalization.py')
audit=importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)
SEEDS=('17','23','41'); STEPS=('0','20','40','60','80')

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def verify_rows(rows, source_rows, words):
    assert len(rows)==len(source_rows) and [r['id'] for r in rows]==[r['id'] for r in source_rows]
    totals={'n':len(rows),'valid':0,'observed_fit':0,'equivalent':0}
    for pred,source in zip(rows,source_rows):
        dfa=(tuple(pred['transitions']),pred['accept_mask'])
        assert audit.bfs_canonical(dfa[0])==dfa[0] and audit.is_minimal(*dfa)
        valid=True
        fit=all(audit.accepts(*dfa,words[q])==y for q,y in source['observations'])
        gold=(tuple(source['target']['transitions']),source['target']['accept_mask'])
        equiv=audit.equivalent(dfa,gold)
        assert pred['valid']==valid and pred['observed_fit']==fit and pred['equivalent']==equiv
        totals['valid']+=valid; totals['observed_fit']+=fit; totals['equivalent']+=equiv
    return totals

def main():
    p=argparse.ArgumentParser(); p.add_argument('--attempt',type=Path,required=True); p.add_argument('--diagnostic',type=Path,required=True); p.add_argument('--out',type=Path,required=True); a=p.parse_args()
    data=json.loads((a.attempt/'train_dev.json').read_text()); orig=json.loads((a.attempt/'dev_results.json').read_text()); result=json.loads(a.diagnostic.read_text())
    assert result['r111_data_sha256']==sha(a.attempt/'train_dev.json')
    assert result['r111_dev_results_sha256']==sha(a.attempt/'dev_results.json')
    assert orig['data_sha256']==sha(a.attempt/'train_dev.json')
    report={'status':'PASS_R112_OUTPUT_AUDIT','independent_model_loading':False,'test_data_accessed':False,'seeds':{}}
    for seed in SEEDS:
        source_train=data['train']; source_dev=data['dev']; block=result['per_seed'][seed]
        report['seeds'][seed]={}
        unique_ids={r['id'] for r in orig['per_seed'][seed]['rows'] if r['candidate_count']==1}
        for step in STEPS:
            saved=block['epochs'][step]
            assert saved['total_epochs']==block['original_n_iter']+int(step)
            assert saved['samples_seen']==len(source_train)*saved['total_epochs']
            tr=verify_rows(saved['train']['rows'],source_train,data['words'])
            dv=verify_rows(saved['dev']['rows'],source_dev,data['words'])
            for split,checked in (('train',tr),('dev',dv)):
                for k in ('n','valid','observed_fit','equivalent'):
                    assert saved[split][k]==checked[k]
            unique_fit=sum(x['observed_fit'] for x in saved['dev']['rows'] if x['id'] in unique_ids)
            unique_eq=sum(x['equivalent'] for x in saved['dev']['rows'] if x['id'] in unique_ids)
            assert saved['dev']['unique_candidate_n']==len(unique_ids)
            assert saved['dev']['unique_candidate_observed_fit']==unique_fit
            assert saved['dev']['unique_candidate_equivalent']==unique_eq
            if step=='0':
                original=orig['per_seed'][seed]
                assert dv['valid']==original['B']['valid'] and dv['observed_fit']==original['B']['observed_fit'] and dv['equivalent']==original['B']['equivalent']
            report['seeds'][seed][step]={'train':tr,'dev':dv,'unique_candidate_n':len(unique_ids),
                                        'unique_candidate_observed_fit':unique_fit,'unique_candidate_equivalent':unique_eq}
    report['status']='PASS_R112_OUTPUT_AUDIT'
    a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
if __name__=='__main__': main()
