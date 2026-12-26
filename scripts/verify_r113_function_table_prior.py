#!/usr/bin/env python3
"""Independent R113 audit; imports no experiment runner and loads no model."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, math, random
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('independent_dfa_audit',ROOT/'scripts/verify_r110_family_generalization.py')
audit=importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)
SEED=1132026; TRAIN_N,DEV_N,TEST_N=4096,512,512; K=8; FIT_SEEDS=('17','23','41'); DRAWS=10000; BOOT_SEED=113202612

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def expected_groups(grammar):
    for offset in range(10000):
        order=random.Random(SEED+offset).sample(range(len(grammar)),TRAIN_N+DEV_N+TEST_N)
        groups=[sorted(order[:TRAIN_N]),sorted(order[TRAIN_N:TRAIN_N+DEV_N]),sorted(order[TRAIN_N+DEV_N:])]
        if all(any(grammar[i][2]==family for i in group) for group in groups for family in range(6)):
            return [set(x) for x in groups],offset
    raise AssertionError('registered family-covered sampling procedure found no split')
def validate_any(row,words,grammar_set):
    dfa=(tuple(row['target']['transitions']),row['target']['accept_mask'])
    assert dfa in grammar_set and audit.bfs_canonical(dfa[0])==dfa[0] and audit.is_minimal(*dfa)
    assert row['self_loops']==sum(dfa[0][2*s+c]==s for s in range(4) for c in range(2))
    assert len(row['observations'])==24 and len({q for q,_ in row['observations']})==24
    assert all(audit.accepts(*dfa,words[q])==y for q,y in row['observations'])

def independent_knn(row,train,table):
    sig=frozenset((int(q),int(y)) for q,y in row['observations'])
    order=sorted(range(len(train)),key=lambda i:(len(sig ^ frozenset((int(q),int(y)) for q,y in train[i]['observations'])),int(train[i]['catalog_index'])))[:K]
    p=np.clip(table[np.asarray([int(train[i]['catalog_index']) for i in order])].mean(axis=0,dtype=np.float32),1e-6,1-1e-6)
    return p

def candidates(row,positive,full):
    bits=full
    for q,y in row['observations']:
        pos=positive[int(q)]; bits &= pos if y else (full ^ pos)
    return list(iter_bits(bits)),bits
def iter_bits(bits):
    while bits:
        b=bits&-bits; yield b.bit_length()-1; bits^=b
def rank(ids,p,table,obs):
    unseen=np.ones(table.shape[1],dtype=bool); unseen[[q for q,_ in obs]]=False
    yy=table[np.asarray(ids,dtype=np.int32)][:,unseen].astype(np.float32,copy=False); pp=np.clip(np.asarray(p,dtype=np.float32)[unseen],1e-6,1-1e-6)
    sc=-(yy*np.log(pp)[None,:]+(1-yy)*np.log1p(-pp)[None,:]).sum(axis=1)
    ix=int(np.argmin(sc)); return ids[ix],float(sc[ix])
def ci(deltas):
    x=np.asarray(deltas,dtype=np.float64); rng=np.random.Generator(np.random.PCG64(BOOT_SEED)); idx=rng.integers(0,len(x),size=(DRAWS,len(x)))
    m=x[idx].mean(axis=1); return [float(np.quantile(m,.025)),float(np.quantile(m,.975))]
def summary(rows,arm):
    if arm=='B': return {'n':len(rows),'valid':sum(r['B_valid'] for r in rows),'equivalent':sum(r['B_equivalent'] for r in rows),'mean_table_accuracy':float(np.mean([r['B_table_accuracy'] for r in rows])),'table_exact':sum(r['B_table_exact'] for r in rows)}
    if arm in ('T','K'): return {'n':len(rows),'mean_table_accuracy':float(np.mean([r[f'{arm}_table_accuracy'] for r in rows])),'table_exact':sum(r[f'{arm}_table_exact'] for r in rows),'brier':float(np.mean([r[f'{arm}_brier'] for r in rows])),'log_loss':float(np.mean([r[f'{arm}_log_loss'] for r in rows]))}
    k=f'{arm}_equivalent'; return {'n':len(rows),'equivalent':sum(r[k] for r in rows),'equivalence_rate':sum(r[k] for r in rows)/len(rows)}
def verify_timing(block,n):
    expected={'A_candidate','B_structure','T_table','K_table','CT_table_candidate','CK_knn_candidate'}
    assert set(block)==expected
    for name,item in block.items():
        raw=np.asarray(item['raw_nanoseconds'],dtype=np.float64)
        assert len(raw)==5*n==item['samples'] and np.all(raw>0)
        assert abs(item['median_us']-float(np.median(raw)/1000))<1e-9
        assert abs(item['p95_us']-float(np.quantile(raw,.95)/1000))<1e-9
        assert abs(item['throughput_per_second']-float(1e9/np.mean(raw)))<1e-9

def verify_results(data, result, grammar, table, positive, full):
    target_index={item[:2]:i for i,item in enumerate(grammar)}
    train=data['train']; evalrows=data['dev'] if data['stage']=='development' else data['rows']
    report={'seeds':{},'n':len(evalrows)}
    for seed in FIT_SEEDS:
        block=result['per_seed'][seed]; saved=block['rows']; assert len(saved)==len(evalrows)==512
        rebuilt=[]; knn_table=table[np.asarray([r['catalog_index'] for r in train],dtype=np.int32)]
        for src,pred in zip(evalrows,saved):
            assert src['id']==pred['id']; ids,bits=candidates(src,positive,full); assert ids and len(ids)==pred['candidate_count']
            gold=(tuple(src['target']['transitions']),src['target']['accept_mask']); tid=target_index[gold]
            assert bool(bits&(1<<tid))==pred['target_in_candidates'] is True
            aidx=ids[0]; assert pred['A_index']==aidx and (tuple(pred['A']['transitions']),pred['A']['accept_mask'])==grammar[aidx][:2]
            bdfa=(tuple(pred['B']['transitions']),pred['B']['accept_mask']); bvalid=(audit.bfs_canonical(bdfa[0])==bdfa[0] and audit.is_minimal(*bdfa))
            beq=audit.equivalent(bdfa,gold); bbits=np.asarray([audit.accepts(*bdfa,w) for w in data['words']],dtype=np.uint8)
            true=table[tid]; obsfit=all(audit.accepts(*bdfa,data['words'][q])==y for q,y in src['observations'])
            tp=np.asarray(pred['T_probabilities'],dtype=np.float32); kp=np.asarray(pred['K_probabilities'],dtype=np.float32)
            assert tp.shape==(511,) and kp.shape==(511,) and np.all((tp>=1e-6)&(tp<=1-1e-6))
            kexpected=independent_knn(src,train,knn_table); assert np.allclose(kp,kexpected,atol=1e-7,rtol=0)
            tbits=(tp>=.5).astype(np.uint8); kbits=(kp>=.5).astype(np.uint8)
            tc,ts=rank(ids,tp,table,src['observations']); kc,ks=rank(ids,kp,table,src['observations'])
            assert pred['CT_index']==tc and pred['CK_index']==kc
            assert abs(pred['CT_score']-ts)<1e-4 and abs(pred['CK_score']-ks)<1e-4
            for arm,idx in (('CT',tc),('CK',kc)):
                assert (tuple(pred[arm]['transitions']),pred[arm]['accept_mask'])==grammar[idx][:2]
                assert pred[f'{arm}_equivalent']==audit.equivalent(grammar[idx][:2],gold)
            assert pred['B_valid']==bvalid and pred['B_equivalent']==beq
            assert abs(pred['B_table_accuracy']-float((bbits==true).mean()))<1e-12
            assert pred['B_table_exact']==bool(np.array_equal(bbits,true))
            assert abs(pred['T_table_accuracy']-float((tbits==true).mean()))<1e-12 and pred['T_table_exact']==bool(np.array_equal(tbits,true))
            assert abs(pred['K_table_accuracy']-float((kbits==true).mean()))<1e-12 and pred['K_table_exact']==bool(np.array_equal(kbits,true))
            for arm,pv in (('T',tp),('K',kp)):
                assert abs(pred[f'{arm}_brier']-float(np.mean((pv.astype(np.float64)-true)**2)))<1e-10
                assert abs(pred[f'{arm}_log_loss']-float(-np.mean(true*np.log(pv)+(1-true)*np.log1p(-pv))))<1e-10
            assert pred['A_equivalent']==audit.equivalent(grammar[aidx][:2],gold)
            rebuilt.append(pred)
        for arm in ('A','B','T','K','CT','CK'):
            assert block[arm]==summary(rebuilt,arm),(seed,arm)
        for name,left,right in [('T_minus_B_table_accuracy','T_table_accuracy','B_table_accuracy'),('CT_minus_CK_equivalent','CT_equivalent','CK_equivalent'),('CT_minus_A_equivalent','CT_equivalent','A_equivalent')]:
            deltas=[float(r[left])-float(r[right]) for r in rebuilt]; assert abs(block[name]['mean']-float(np.mean(deltas)))<1e-12
            assert np.allclose(block[name]['deltas'],deltas,atol=0,rtol=0) and np.allclose(block[name]['ci95'],ci(deltas),atol=1e-12,rtol=0)
        report['seeds'][seed]={arm:summary(rebuilt,arm) for arm in ('A','B','T','K','CT','CK')}
    return report

def main():
    p=argparse.ArgumentParser(); p.add_argument('--data',required=True); p.add_argument('--dev-results'); p.add_argument('--train-dev'); p.add_argument('--gate'); p.add_argument('--test-results'); p.add_argument('--out',required=True); a=p.parse_args()
    d=json.loads(Path(a.data).read_text()); grammar=audit.enumerate_grammar(); assert len(grammar)==56014 and d['catalog_size']==56014 and d['dataset_seed']==SEED
    runner=ROOT/'experiments/faustus_minimal/dfa_reconstruction/r113_function_table_prior.py'; protocol=ROOT/'research/R113_DFA_FUNCTION_TABLE_PRIOR_PREREGISTRATION_20261226.md'
    r110=ROOT/'experiments/faustus_minimal/dfa_reconstruction/r110_family_generalization.py'
    assert sha(r110)=='418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c'
    assert d.get('wrapper_sha256')==sha(runner) and d.get('protocol_sha256')==sha(protocol)
    words=d['words']; assert words==[ ''.join(bits) for n in range(9) for bits in __import__('itertools').product(('a','b'),repeat=n)]
    g,offset=expected_groups(grammar); assert d['sample_offset']==offset
    grammar_set={(x[0],x[1]) for x in grammar}; report={'status':'PASS_R113_DATA_AUDIT','grammar_size':len(grammar),'stage':d['stage'],'sample_offset':offset}
    if d['stage']=='development':
        for key,n,expect in (('train',TRAIN_N,g[0]),('dev',DEV_N,g[1])):
            rows=d[key]; assert len(rows)==n and {r['catalog_index'] for r in rows}==expect
            assert [r['catalog_index'] for r in rows]==sorted(expect)
            for row in rows: validate_any(row,words,grammar_set)
        assert not ({r['catalog_index'] for r in d['train']} & {r['catalog_index'] for r in d['dev']})
    else:
        assert a.gate and a.train_dev
        rows=d['rows']; assert len(rows)==TEST_N and {r['catalog_index'] for r in rows}==g[2]
        assert [r['catalog_index'] for r in rows]==sorted(g[2])
        for row in rows: validate_any(row,words,grammar_set)
        gate=json.loads(Path(a.gate).read_text()); assert gate['authorized_test'] and d['dev_gate_sha256']==sha(a.gate)
        assert d.get('wrapper_sha256')==gate['wrapper_sha256'] and d.get('protocol_sha256')==gate['protocol_sha256']
        if a.train_dev:
            dev_data=json.loads(Path(a.train_dev).read_text())
            assert dev_data['status']=='R113_TRAIN_DEV_ONLY' and dev_data['dataset_seed']==SEED
            d['train']=dev_data['train']
    report['data_rows_audited']=TRAIN_N+DEV_N+len(d.get('dev',d.get('rows',[]))) if d['stage']=='development' else TEST_N
    if a.dev_results or a.test_results:
        respath=Path(a.dev_results or a.test_results); result=json.loads(respath.read_text())
        packed=audit.make_bitsets(grammar,words); positive,full=packed
        # Independent dense membership matrix, built directly from the independent grammar.
        bit_table=np.asarray([[audit.accepts(t,m,w) for w in words] for t,m,_ in grammar],dtype=np.uint8)
        if a.dev_results:
            assert result['data_sha256']==sha(a.data)
            assert result['r110_runner_sha256']==sha(r110)
            assert result['runner_sha256']==sha(runner) and result['protocol_sha256']==sha(protocol)
            assert set(result['dev_timing'])==set(FIT_SEEDS)
            for seed in FIT_SEEDS: verify_timing(result['dev_timing'][seed],DEV_N)
            report['output_audit']=verify_results(d,result,grammar,bit_table,positive,full)
            report['status']='PASS_R113_DATA_AND_OUTPUT_AUDIT'
            report['data_sha256']=sha(a.data); report['dev_results_sha256']=sha(a.dev_results)
            report['runner_sha256']=sha(runner); report['protocol_sha256']=sha(protocol)
            if a.gate:
                gate=json.loads(Path(a.gate).read_text()); assert gate['dev_results_sha256']==sha(a.dev_results)
                mean_t=np.mean([result['per_seed'][s]['T']['mean_table_accuracy'] for s in FIT_SEEDS]); mean_ct=np.mean([result['per_seed'][s]['CT']['equivalence_rate'] for s in FIT_SEEDS]); mean_ck=np.mean([result['per_seed'][s]['CK']['equivalence_rate'] for s in FIT_SEEDS])
                resource_ok=result['process_cpu_seconds']<=1800 and result['peak_rss_kib']<=1024*1024
                assert gate['resource_caps_pass']==bool(resource_ok)
                authorized=all(result['per_seed'][s]['B_n_iter']>0 and result['per_seed'][s]['T_n_iter']>0 for s in FIT_SEEDS) and resource_ok and mean_t>=.90 and mean_ct>=mean_ck
                assert gate['authorized_test']==bool(authorized)
                report['gate_audit']={'authorized_test':bool(authorized),'mean_T_table_accuracy':float(mean_t),'mean_CT_equivalence':float(mean_ct),'mean_CK_equivalence':float(mean_ck)}
        else:
            assert a.train_dev and result['data_sha256']==sha(a.data)
            td=json.loads(Path(a.train_dev).read_text()); d['train']=td['train']
            assert result['runner_sha256']==sha(runner) and result['protocol_sha256']==sha(protocol) and result['r110_runner_sha256']==sha(r110)
            assert result['gate_sha256']==sha(a.gate)
            assert result['dev_results_sha256']==sha(Path(a.train_dev).parent/'dev_results.json')
            assert set(result['timing'])==set(FIT_SEEDS)
            for seed in FIT_SEEDS: verify_timing(result['timing'][seed],TEST_N)
            report['output_audit']=verify_results(d,result,grammar,bit_table,positive,full)
            report['status']='PASS_R113_TEST_OUTPUT_AUDIT'; report['data_sha256']=sha(a.data); report['test_results_sha256']=sha(a.test_results)
    Path(a.out).write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
if __name__=='__main__': main()
