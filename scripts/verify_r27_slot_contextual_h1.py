#!/usr/bin/env python3
"""Independent fold/prediction/paired-bootstrap audit for slot-conditioned R27 H1."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,pathlib,random,importlib.util
from collections import defaultdict
import numpy as np

SOURCE_SHA='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d'
SOURCE_BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
ART={'config.json':'69c94b0222d5d1f4b0ad027ca7416cdafb98378cbbb8305d0bf47c9365c60c83','tokenizer_config.json':'a025160ef0431f1a392f6f050c1310f4c5d9fb6f275932dbccba73c4d214bf10','vocab.txt':'07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3','tokenizer.json':'ce64fce797c24f68df90b40a3f74f579b336a493db14bd583fd520ea0d8c9a98','model.safetensors':'5e3f1108e3cb34ee048634875d8482665b65ac713291a7e32396fb18f6ff0063'}
SEEDS=(17,23,29)
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--input',required=True,type=pathlib.Path);ap.add_argument('--model-dir',required=True,type=pathlib.Path);ap.add_argument('--folds',required=True,type=pathlib.Path);ap.add_argument('--baseline',required=True,type=pathlib.Path);ap.add_argument('--run',required=True,type=pathlib.Path);ap.add_argument('--audit',required=True,type=pathlib.Path);a=ap.parse_args()
    raw=a.input.read_bytes();blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    if sha(raw)!=SOURCE_SHA or blob!=SOURCE_BLOB:raise SystemExit('SOURCE_PIN_MISMATCH')
    for name,digest in ART.items():
        if sha((a.model_dir/name).read_bytes())!=digest:raise SystemExit('MODEL_ARTIFACT_HASH_MISMATCH '+name)
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline='')));folds=json.loads(a.folds.read_text())
    if len(rows)!=2905 or folds.get('status')!='FROZEN_TRAIN_ONLY_SLOT_FOLDS':raise SystemExit('SCHEMA_MISMATCH')
    root=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('independent_cypher_parser',root/'scripts/verify_r27_zograscope_mechanics.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    labels=[]
    for row in rows:
        ast=mod.parse(row['mr'])
        for match in ast['matches']:
            for node in match['nodes']:
                for cond in node['where']:cond[1]='<R27_VALUE_SLOT>'
        labels.append(json.dumps(ast,sort_keys=True,separators=(',',':'),ensure_ascii=False))
    idx={r['id']:i for i,r in enumerate(rows)}
    baseline={}
    for line in (a.baseline/'predictions.jsonl').read_text().splitlines():
        z=json.loads(line)
        if z['model']=='wfa_linear':baseline[z['seed'],z['row_id']]=z
    pred=[json.loads(line) for line in (a.run/'predictions.jsonl').read_text().splitlines()];by=defaultdict(dict)
    for z in pred:by[z['seed']][z['row_id']]=z
    timings=defaultdict(list)
    for line in (a.run/'contextual_batch1_timings.jsonl').read_text().splitlines():
        z=json.loads(line);timings[z['seed']].append(z)
    manifests=json.loads((a.run/'run_manifest.json').read_text());base_manifest=json.loads((a.baseline/'run_manifest.json').read_text());base_audit=json.loads((a.baseline/'independent_audit.json').read_text())
    if base_audit.get('status')!='PASS_INDEPENDENT_SLOT_SCREEN_AUDIT' or base_audit.get('H3_screen_decision')!='FAIL':raise SystemExit('BASELINE_AUDIT_MISMATCH')
    if manifests['source']['sha256']!=SOURCE_SHA or manifests['fold_file_sha256']!=sha(a.folds.read_bytes()) or base_manifest['fold_file_sha256']!=sha(a.folds.read_bytes()):raise SystemExit('RUN_MANIFEST_MISMATCH')
    groups_by_seed={};fold_audit=[];metrics=[];time_metrics=[];all_ok=True;rng=random.Random(20261205);boot=[]
    for f in folds['seeds']:
        seed=f['seed'];tr=set(f['train_row_ids']);va=set(f['validation_row_ids']);allids=set(idx)
        tq={rows[idx[x]]['mr'] for x in tr};vq={rows[idx[x]]['mr'] for x in va};ti={rows[idx[x]]['nl_bracketed'] for x in tr};vi={rows[idx[x]]['nl_bracketed'] for x in va}
        supports={labels[idx[x]] for x in tr};unsupported=sum(labels[idx[x]] not in supports for x in va)
        fold_ok=tr.isdisjoint(va) and tr|va==allids and not tq&vq and not ti&vi and unsupported==0
        fold_audit.append({'seed':seed,'train_rows':len(tr),'validation_rows':len(va),'query_group_overlap':len(tq&vq),'bracketed_input_overlap':len(ti&vi),'unsupported_labels':unsupported,'partition_complete':tr|va==allids,'status':'PASS' if fold_ok else 'FAIL'});all_ok &= fold_ok
        recs=[];predbad=0
        for rid in f['validation_row_ids']:
            z=by[seed].get(rid);b=baseline.get((seed,rid));i=idx[rid]
            if z is None or b is None:predbad+=1;continue
            g=sha(labels[i].encode());predbad+=int(z['gold_skeleton_sha256']!=g or z['gold_skeleton_sha256']!=b['gold_skeleton_sha256'] or z['lexical_skeleton_sha256']!=b['predicted_skeleton_sha256'] or z['query_group_sha256']!=sha(rows[i]['mr'].encode()))
            recs.append(z)
        predbad+=max(0,len(by[seed])-len(va));lex=[int(z['lexical_skeleton_sha256']==z['gold_skeleton_sha256']) for z in recs];ctx=[int(z['contextual_skeleton_sha256']==z['gold_skeleton_sha256']) for z in recs]
        groups=defaultdict(list)
        for z,l,c in zip(recs,lex,ctx):groups[z['query_group_sha256']].append(c-l)
        keys=sorted(groups);deltas=[]
        for _ in range(10000):
            draw=[keys[rng.randrange(len(keys))] for _ in keys];vals=[v for k in draw for v in groups[k]];deltas.append(sum(vals)/len(vals))
        deltas.sort();obs=float(np.mean(ctx)-np.mean(lex));boot.append({'seed':seed,'query_groups':len(keys),'lexical_micro':float(np.mean(lex)),'contextual_micro':float(np.mean(ctx)),'delta_contextual_minus_lexical':obs,'ci95':[deltas[250],deltas[9749]],'resamples':10000,'status':'PASS' if len(recs)==len(va) and predbad==0 else 'FAIL'})
        classes=sorted({labels[idx[x]] for x in f['validation_row_ids']});macro_lex=float(np.mean([np.mean([l for z,l in zip(recs,lex) if z['gold_skeleton_sha256']==sha(c.encode())]) for c in classes]));macro_ctx=float(np.mean([np.mean([cval for z,cval in zip(recs,ctx) if z['gold_skeleton_sha256']==sha(c.encode())]) for c in classes]))
        metrics.append({'seed':seed,'rows':len(recs),'eligible_classes':len(classes),'lexical_micro':float(np.mean(lex)),'contextual_micro':float(np.mean(ctx)),'lexical_macro':macro_lex,'contextual_macro':macro_ctx,'prediction_mismatches':predbad,'audit_status':'PASS' if len(recs)==len(va) and predbad==0 else 'FAIL'});all_ok &= len(recs)==len(va) and predbad==0
        ts=timings[seed];validids=set(f['validation_row_ids']);time_ok=len(ts)==30 and all(x['row_id'] in validids and x['latency_ms']>0 and x['prediction_matches_cached_batch'] for x in ts) and len({x['row_id'] for x in ts})==30
        all_ok &= time_ok
        lat=np.asarray([x['latency_ms'] for x in ts],dtype=np.float64)
        time_metrics.append({'seed':seed,'timed_rows':len(ts),'p50_ms':float(np.percentile(lat,50)),'p95_ms':float(np.percentile(lat,95)),'p99_ms':float(np.percentile(lat,99)),'prediction_checks_match':time_ok,'status':'PASS' if time_ok else 'FAIL'})
    mean_delta=float(np.mean([x['delta_contextual_minus_lexical'] for x in boot]));h1='NOT_DECIDED_AUDIT_FAIL' if not all_ok else ('PASS_TRAIN_ONLY_SCREEN' if mean_delta>=.03 and all(x['ci95'][0]>0 for x in boot) else 'FAIL_FROZEN_CLS_CANDIDATE')
    out={'status':'PASS_INDEPENDENT_SLOT_H1_AUDIT' if all_ok else 'FAIL_INDEPENDENT_SLOT_H1_AUDIT','source_sha256':sha(raw),'fold_sha256':sha(a.folds.read_bytes()),'model_artifacts':ART,'folds':fold_audit,'seed_metrics':metrics,'paired_query_group_bootstrap':boot,'mean_seed_delta':mean_delta,'batch1_contextual_full_path_latency':time_metrics,'h1_screen_decision':h1,'bootstrap_seed':20261205,'bootstrap_resamples_per_seed':10000,'validation_previously_viewed_by_h3':True,'H2':'NOT_RUN','H3':'SEPARATE_R27_H3_FAIL'}
    a.audit.parent.mkdir(parents=True,exist_ok=True);a.audit.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2));return 0 if all_ok else 1

if __name__=='__main__':raise SystemExit(main())
