#!/usr/bin/env python3
"""Independent replay audit for R63 marker-passing versus MLP H3."""
from __future__ import annotations
import argparse,hashlib,json,random
from collections import defaultdict
from pathlib import Path
import numpy as np
REL=('contains','precedes','assigned_to','derived_from')
RIX={r:i for i,r in enumerate(REL)}
TRAIN_SHA='056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777'
CONF_SHA='2b069172fdf041d753719eddd134c29588fe5211a317d56cf4c4515063b3ad2d'
SEEDS=('11','23','37')

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]

def independent_vectors(row):
    entities=sorted(row['entities']);index={x:i for i,x in enumerate(entities)}
    relation=np.zeros((4,14,14),dtype=np.float32)
    for edge in row['facts']:
        relation[RIX[edge['relation']],index[edge['source']],index[edge['target']]]=1.
    base=np.zeros(796,dtype=np.float32);base[:784]=relation.reshape(-1);offset=784
    for label in (row['rule']['body1'],row['rule']['body2'],row['rule']['head']):
        base[offset+RIX[label]]=1.;offset+=4
    vectors=[]
    for query in row['queries']:
        v=np.zeros(828,dtype=np.float32);v[:796]=base;offset=796
        v[offset+RIX[query['predicate']]]=1.;offset+=4
        v[offset+index[query['source']]]=1.;offset+=14
        v[offset+index[query['target']]]=1.;vectors.append(v)
    return np.asarray(vectors,dtype=np.float32)

def independent_marker(row):
    by_source=defaultdict(set)
    for f in row['facts']:by_source[(f['relation'],f['source'])].add(f['target'])
    b1,b2,head=(row['rule']['body1'],row['rule']['body2'],row['rule']['head'])
    reached=set()
    for f in row['facts']:
        if f['relation']==b1:
            for middle in by_source[(b1,f['source'])]:
                for end in by_source.get((b2,middle),()):
                    reached.add((head,f['source'],end))
    return [(q['predicate'],q['source'],q['target']) in reached for q in row['queries']]

def gate_rows(train):
    cells=defaultdict(list)
    for i,r in enumerate(train):cells[(r['schema_id'],r['path_orientation'])].append(i)
    rng=random.Random(631011);held=set()
    for key in sorted(cells):
        indices=sorted(cells[key]);rng.shuffle(indices);held.update(indices[:50])
    return held

def cluster_scores(pred,gold,rows):
    out=[];offset=0
    for row in rows:
        n=len(row['queries'])
        out.append(float(np.mean(np.asarray(pred[offset:offset+n])==np.asarray(gold[offset:offset+n]))))
        offset+=n
    return out

def replay_boot_accuracy(m,n):
    m=np.asarray(m,float);n=np.asarray(n,float);rng=np.random.default_rng(631012);values=[];k=m.shape[1]
    for _ in range(10000):
        ix=rng.integers(0,k,k);values.append(float(np.mean(m[:,ix])-np.mean(n[:,ix])))
    return {'mean_delta':float(np.mean(m)-np.mean(n)),
            'ci95_percentile':[float(np.quantile(values,.025)),float(np.quantile(values,.975))],
            'resamples':10000,'seed':631012}

def replay_boot_speed(m,n):
    m=np.asarray(m,float);n=np.asarray(n,float);rng=np.random.default_rng(631014);values=[];k=len(m)
    for _ in range(10000):
        ix=rng.integers(0,k,k);values.append(float(np.median(n[ix])/np.median(m[ix])))
    return {'ratio':float(np.median(n)/np.median(m)),
            'ci95_percentile':[float(np.quantile(values,.025)),float(np.quantile(values,.975))],
            'resamples':10000,'seed':631014}

def compare(x,y,path,errors):
    if isinstance(x,(int,float)) and isinstance(y,(int,float)):
        if not np.isclose(x,y,rtol=0,atol=1e-9):errors.append(f'value:{path}:{x}:{y}')
    elif isinstance(x,list) and isinstance(y,list):
        if len(x)!=len(y):errors.append(f'length:{path}')
        else:
            for i,(a,b) in enumerate(zip(x,y)):compare(a,b,f'{path}[{i}]',errors)
    elif isinstance(x,dict) and isinstance(y,dict):
        for k,v in x.items():
            if k not in y:errors.append(f'missing:{path}.{k}')
            else:compare(v,y[k],f'{path}.{k}',errors)
    elif x!=y:errors.append(f'value:{path}:{x}:{y}')

def audit(train,confirmation,predictions,metrics,runtime_samples,model_dir):
    errors=[]
    if sha('results/r63_train_feasibility_20261205_r5/train.jsonl')!=TRAIN_SHA:errors.append('registered_train_hash')
    if sha('results/r63_h3_marker_mlp_20261205_r1/confirmation.jsonl')!=CONF_SHA:errors.append('registered_confirmation_hash')
    if len(train)!=12000 or len(confirmation)!=4800:errors.append('row_count')
    held=gate_rows(train)
    gate_rows_data=[r for i,r in enumerate(train) if i in held]
    # Rebuild the train feature vectors in the exact registered row/query order.
    Xgate=[];ygate=[]
    for i,row in enumerate(train):
        xx=independent_vectors(row)
        for j,q in enumerate(row['queries']):
            if i in held:Xgate.append(xx[j]);ygate.append(q['answer']=='TRUE')
    Xgate=np.asarray(Xgate,np.float32);ygate=np.asarray(ygate,bool)
    gate_recalc={}
    import joblib
    for seed in SEEDS:
        model=joblib.load(Path(model_dir)/f'gate_seed{seed}.joblib')
        pred=model.predict(Xgate).astype(bool)
        per=cluster_scores(pred,ygate,gate_rows_data)
        gate_recalc[seed]={'query_accuracy':float(np.mean(pred==ygate)),
            'cluster_accuracy_mean':float(np.mean(per)),'cluster_accuracy_min':float(np.min(per))}
    gate_mean=float(np.mean([gate_recalc[s]['query_accuracy'] for s in SEEDS]))
    gate_min=float(min(gate_recalc[s]['query_accuracy'] for s in SEEDS))
    gate_pass=gate_mean>=.95 and gate_min>=.90
    if not gate_pass:errors.append('inadequacy_gate_should_not_be_scored')
    compare(gate_recalc,metrics['adequacy_gate']['per_seed'],'adequacy',errors)
    if metrics['adequacy_gate']['pass']!=gate_pass:errors.append('adequacy_decision')
    scored=metrics.get('status')=='SCORED_NEEDS_INDEPENDENT_REPLAY'
    if not gate_pass:
        if scored or metrics.get('status')!='NOT_RUN_INADEQUATE_MLP':errors.append('inadequacy_status')
        if predictions or runtime_samples:errors.append('inadequate_gate_has_confirmation_outputs')
        return {'status':'PASS_INDEPENDENT_REPLAY' if not errors else 'FAIL_INDEPENDENT_REPLAY',
            'errors':len(errors),'first_errors':errors[:40],'H3':'NOT_RUN',
            'gate_recomputed':gate_recalc,'confirmation_rows':len(confirmation)}
    if not scored:errors.append('missing_score_after_gate_pass')
    if len(predictions)!=4800:errors.append('prediction_row_count')
    import joblib
    models={seed:joblib.load(Path(model_dir)/f'mlp_seed{seed}.joblib') for seed in SEEDS}
    gold={};mcorrect=[];ncorrect={s:[] for s in SEEDS};preds={s:[] for s in SEEDS};marker=[]
    for row,pr in zip(confirmation,predictions):
        if row['cluster_id']!=pr.get('cluster_id'):errors.append('cluster_order')
        answers=[q['answer']=='TRUE' for q in row['queries']]
        if pr.get('gold_answers')!=answers:errors.append(f'gold:{row["cluster_id"]}')
        expected_m=independent_marker(row);stored_m=pr['systems']['M']['answers']
        if expected_m!=stored_m:errors.append(f'marker_replay:{row["cluster_id"]}')
        marker.extend(expected_m);mcorrect.append([a==b for a,b in zip(expected_m,answers)])
        xx=independent_vectors(row)
        for seed in SEEDS:
            expected=models[seed].predict(xx).astype(bool).tolist()
            stored=pr['systems']['N'][seed]['answers']
            if expected!=stored:errors.append(f'mlp_replay:{seed}:{row["cluster_id"]}')
            preds[seed].extend(stored);ncorrect[seed].append([a==b for a,b in zip(stored,answers)])
    mcluster=[float(np.mean(x)) for x in mcorrect]
    nclusters=np.asarray([[float(np.mean(x)) for x in ncorrect[s]] for s in SEEDS])
    per_system={'M':{'accuracy':float(np.mean(marker))}}
    all_gold=np.asarray([q['answer']=='TRUE' for r in confirmation for q in r['queries']])
    for s in SEEDS:
        per_system[f'N:{s}']={'accuracy':float(np.mean(np.asarray(preds[s])==all_gold))}
    compare(per_system,metrics['per_system'],'per_system',errors)
    diff=replay_boot_accuracy([mcluster],nclusters)
    compare(diff,metrics['paired_accuracy_delta_M_minus_N'],'accuracy_bootstrap',errors)
    if len(runtime_samples)!=28:errors.append('timing_sample_count')
    grouped=defaultdict(list);by_pass=defaultdict(list)
    for sample in runtime_samples:
        lat=sample.get('latencies_seconds',[])
        if len(lat)!=200 or any(not np.isfinite(x) or x<=0 for x in lat):errors.append('latency_vector')
        if sample.get('method')=='M' and sample.get('seed')!='gold':errors.append('marker_seed')
        if sample.get('method')=='N' and sample.get('seed') not in SEEDS:errors.append('mlp_seed')
        grouped[(sample.get('method'),sample.get('seed'))].append(np.asarray(lat,float))
        by_pass[sample.get('pass_index')].append((sample.get('method'),sample.get('seed')))
    for p in range(7):
        pair=by_pass[p]
        if len(pair)!=4 or sum(m=='M' for m,s in pair)!=1 or {s for m,s in pair if m=='N'}!=set(SEEDS):errors.append(f'pass_order:{p}')
    mcluster_t=np.mean(grouped[('M','gold')],axis=0)
    ncluster_t=np.mean([np.mean(grouped[('N',s)],axis=0) for s in SEEDS],axis=0)
    speed=replay_boot_speed(mcluster_t,ncluster_t)
    compare(speed,metrics['speed_ratio_N_over_M'],'speed_bootstrap',errors)
    mrss=max(x['peak_rss_kib'] for x in runtime_samples if x['method']=='M')
    nrss=max(x['peak_rss_kib'] for x in runtime_samples if x['method']=='N')
    compare(mrss,metrics['runtime_resources']['marker_peak_rss_kib'],'marker_rss',errors)
    compare(nrss,metrics['runtime_resources']['mlp_peak_rss_kib'],'mlp_rss',errors)
    accpass=diff['ci95_percentile'][0]>-.01;accfail=diff['ci95_percentile'][1]<=-.01
    sppass=speed['ci95_percentile'][0]>2.;spfail=speed['ci95_percentile'][1]<2.
    marker_acc=float(np.mean(marker))
    decision='FAIL' if marker_acc<1. else 'PASS' if accpass and sppass and mrss<=nrss else 'FAIL' if accfail or spfail or mrss>nrss else 'UNCERTAIN'
    if decision!=metrics['decisions']['H3']:errors.append('decision_mismatch')
    return {'status':'PASS_INDEPENDENT_REPLAY' if not errors else 'FAIL_INDEPENDENT_REPLAY',
        'errors':len(errors),'first_errors':errors[:40],'H3':decision,'gate_recomputed':gate_recalc,
        'accuracy_delta':diff,'speed_ratio':speed,'confirmation_rows':len(confirmation)}

def main():
    p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--confirmation',required=True)
    p.add_argument('--predictions',required=True);p.add_argument('--metrics',required=True)
    p.add_argument('--runtime-samples',required=True);p.add_argument('--model-dir',required=True);p.add_argument('--report',required=True);a=p.parse_args()
    tr=read(a.train);co=read(a.confirmation);pr=read(a.predictions);mt=json.loads(Path(a.metrics).read_text());rs=json.loads(Path(a.runtime_samples).read_text())
    r=audit(tr,co,pr,mt,rs,a.model_dir)
    r.update({'train_sha256':sha(a.train),'confirmation_sha256':sha(a.confirmation),
        'predictions_sha256':sha(a.predictions),'metrics_sha256':sha(a.metrics)})
    Path(a.report).write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':r['status'],'errors':r['errors'],'H3':r.get('H3'),'first_errors':r['first_errors'][:5]},sort_keys=True))
    if r['status']!='PASS_INDEPENDENT_REPLAY':raise SystemExit(1)
if __name__=='__main__':main()
