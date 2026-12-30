#!/usr/bin/env python3
"""R27 train-only grouped skeleton prediction feasibility screen.

No raw examples are written to output. See research/R27_PARSER_FEASIBILITY_PLAN.md.
"""
from __future__ import annotations
import argparse, csv, hashlib, io, json, os, pathlib, platform, random, subprocess, sys, time
from collections import defaultdict

import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits

EXPECTED_SHA = 'b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d'
EXPECTED_BLOB = 'f126b8ad663ca81c37547650efad99247a4288ce'
EXPECTED_FIELDS = ['id','nl','mr','nl_gold_linked','nl_bracketed','entities','num_nodes','template_id','type','return_count']
SEEDS = [17, 23, 29]
SENTINEL = '<R27_VALUE_SLOT>'

def sha(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def stable_json(x) -> bytes: return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()

def load_rows(path):
    raw = path.read_bytes()
    blob = hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    if sha(raw) != EXPECTED_SHA or blob != EXPECTED_BLOB: raise ValueError('SOURCE_DIGEST_MISMATCH')
    rows = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'), newline='')))
    if len(rows) != 2905 or list(rows[0]) != EXPECTED_FIELDS: raise ValueError('SOURCE_SCHEMA_MISMATCH')
    return raw, rows

def skeleton(query):
    from cypher_ast import parse
    ast = parse(query)
    for match in ast['matches']:
        for node in match['nodes']:
            for cond in node['where']: cond[1] = SENTINEL
    return stable_json(ast).decode()

def make_fold(rows, seed):
    by_class, by_query, nl_rows = defaultdict(list), defaultdict(set), defaultdict(list)
    labels = [skeleton(r['mr']) for r in rows]
    for i, (r, label) in enumerate(zip(rows, labels)):
        by_class[label].append(i); by_query[label].add(r['mr']); nl_rows[r['nl']].append(i)
    # Query groups are salted-hash ordered; one entire exact raw-MR group is held out per eligible label.
    held_query = {}
    for label, queries in by_query.items():
        if len(queries) >= 2:
            held_query[label] = min(queries, key=lambda q: hashlib.sha256(f'{seed}\0{q}'.encode()).hexdigest())
    valid, train = set(), set()
    for i, (r, label) in enumerate(zip(rows, labels)):
        (valid if held_query.get(label) == r['mr'] else train).add(i)
    # Keep each repeated exact raw NL group indivisible, with validation taking precedence.
    for inds in nl_rows.values():
        has_v = any(i in valid for i in inds)
        if has_v:
            for i in inds: train.discard(i); valid.add(i)
        else:
            for i in inds: valid.discard(i); train.add(i)
    train_labels = {labels[i] for i in train}
    # A label must remain train-supported; if NL grouping moved all of its rows, move its held query back.
    for label in held_query:
        if label not in train_labels:
            inds = [i for i in range(len(rows)) if labels[i] == label]
            for i in inds: valid.discard(i); train.add(i)
            train_labels.add(label)
    eligible = {label for label, qs in by_query.items() if len(qs) >= 2}
    valid = {i for i in valid if labels[i] in eligible and labels[i] in train_labels}
    return sorted(train), sorted(valid), labels

def metric(y, pred, labels):
    acc = float(np.mean(np.asarray(y) == np.asarray(pred))) if y else 0.0
    class_acc = [float(np.mean(np.asarray(pred)[np.asarray(y)==c] == c)) for c in sorted(set(y))]
    return {'micro_exact':acc, 'macro_exact':float(np.mean(class_acc)) if class_acc else 0.0,
            'n':len(y), 'classes':len(set(y))}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input',required=True,type=pathlib.Path); ap.add_argument('--out',required=True,type=pathlib.Path)
    ap.add_argument('--registered-commit',required=True); ap.add_argument('--model',choices=['linear','mlp'],default='linear')
    a=ap.parse_args(); repo=pathlib.Path(__file__).resolve().parents[2]
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
    if head != a.registered_commit: raise SystemExit('COMMIT_MISMATCH '+head)
    if subprocess.check_output(['git','status','--porcelain'],cwd=repo,text=True).strip(): raise SystemExit('DIRTY_CHECKOUT')
    if a.out.exists() and any(a.out.iterdir()): raise SystemExit('REFUSE_NONEMPTY_OUTPUT')
    raw, rows = load_rows(a.input); a.out.mkdir(parents=True,exist_ok=True)
    reports=[]; pred_records=[]; fold_records=[]
    # Train-only folds are frozen before model fitting; retain membership hashes, not row text.
    for seed in SEEDS:
        train, valid, skels = make_fold(rows, seed)
        labels = sorted({skels[i] for i in train}); label_id={v:i for i,v in enumerate(labels)}
        ytr=np.array([label_id[skels[i]] for i in train]); yv=np.array([label_id[skels[i]] for i in valid])
        fold_records.append({'seed':seed,'train_rows':len(train),'validation_rows':len(valid),'eligible_labels':len(set(yv)),
                             'train_row_ids_sha256':sha('\n'.join(rows[i]['id'] for i in train).encode()),
                             'validation_row_ids_sha256':sha('\n'.join(rows[i]['id'] for i in valid).encode()),
                             'train_row_ids':[rows[i]['id'] for i in train],
                             'validation_row_ids':[rows[i]['id'] for i in valid],
                             'label_inventory_sha256':sha('\n'.join(labels).encode())})
        with threadpool_limits(limits=1):
            vec=HashingVectorizer(ngram_range=(1,2), analyzer='word', n_features=2**16, alternate_sign=False, norm='l2', lowercase=True, token_pattern=r'(?u)\b\w+\b')
            Xtr=vec.transform([rows[i]['nl'] for i in train]); Xv=vec.transform([rows[i]['nl'] for i in valid])
            lexical=SGDClassifier(loss='log_loss',alpha=1e-5,max_iter=1000,tol=1e-4,random_state=seed,early_stopping=False)
            t=time.perf_counter(); lexical.fit(Xtr,ytr); lex_fit=time.perf_counter()-t
            t=time.perf_counter(); lp=lexical.predict(Xv); lex_infer=time.perf_counter()-t
            lm=metric(yv.tolist(),lp.tolist(),labels)
            if a.model == 'mlp':
                mlp=MLPClassifier(hidden_layer_sizes=(64,),activation='relu',solver='adam',alpha=1e-4,batch_size=128,learning_rate_init=1e-3,max_iter=40,early_stopping=True,validation_fraction=0.1,n_iter_no_change=5,random_state=seed)
                t=time.perf_counter(); mlp.fit(Xtr,ytr); mlp_fit=time.perf_counter()-t
                t=time.perf_counter(); mp=mlp.predict(Xv); mlp_infer=time.perf_counter()-t
                mm=metric(yv.tolist(),mp.tolist(),labels)
            else:
                mp=lp.copy(); mm=lm.copy(); mlp_fit=0.0; mlp_infer=0.0
        reports.append({'seed':seed,'A_lexical_WFA_proxy':lm,'F_MLP':mm if a.model=='mlp' else None,'fit_seconds':{'lexical':lex_fit,'mlp':mlp_fit},'matrix_inference_seconds':{'lexical':lex_infer,'mlp':mlp_infer},'input_feature_dim':2**16,'model_mode':a.model})
        for i, yt, pl, pm in zip(valid,yv,lp,mp):
            pred_records.append({'seed':seed,'row_id':rows[i]['id'],'gold_label_id':int(yt),'lexical_label_id':int(pl),'mlp_label_id':int(pm) if a.model=='mlp' else None,'gold_skeleton_sha256':sha(skels[i].encode()),'lexical_skeleton_sha256':sha(labels[int(pl)].encode()),'mlp_skeleton_sha256':sha(labels[int(pm)].encode()) if a.model=='mlp' else None})
    (a.out/'folds.json').write_text(json.dumps(fold_records,indent=2,sort_keys=True)+'\n')
    (a.out/'predictions.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in pred_records))
    model_file=repo/'experiments/r27_zograscope/cypher_ast.py'; runner=pathlib.Path(__file__)
    manifest={'status':'TRAIN_ONLY_FEASIBILITY_SCREEN','registered_commit':head,'source':{'repo':'interact-erc/ZOGRASCOPE','commit':'b2f91718b1324fdf8c759131d0d7c47c0eb33373','path':'data/zograscope_train_v1.csv','bytes':len(raw),'sha256':sha(raw),'git_blob':EXPECTED_BLOB},
      'access_boundary':{'official_validation_accessed':False,'iid_test_accessed':False,'compositional_test_accessed':False,'length_test_accessed':False,'graph_dump_accessed':False,'raw_examples_archived':False},
      'environment':{'python':sys.version.split()[0],'platform':platform.platform(),'cpu_model':next((x.split(':',1)[1].strip() for x in pathlib.Path('/proc/cpuinfo').read_text(errors='ignore').splitlines() if x.startswith('model name')),'UNAVAILABLE'),'cpu_count':os.cpu_count(),'threads':1,'energy':'NOT_MEASURED','backend':'scikit-learn / SciPy CSR / CPU'},
      'runner_sha256':sha(runner.read_bytes()),'parser_sha256':sha(model_file.read_bytes()),'folds':fold_records,'seed_results':reports,
      'H1':'NOT_RUN; contextual teacher artifacts and protocol-compliant contextual feature runner must be frozen',
      'H2':'NOT_RUN; no encoder-free student trained or evaluated',
      'H3':'NOT_RUN' if a.model!='mlp' else 'SCREENED lexical hashed linear vs MLP; full process-path latency/RSS and independent verifier pending',
      'limitations':['Targets are value-stripped AST skeletons; entity values are not predicted.','Hashing linear classifier is a WFST-compatible one-state-per-label weighted acceptor proxy; it is not a general finite-state transducer.','Validation is within the already-inspected official train member and is not blind evidence.','This first runner does not measure fresh-process peak RSS or complete tokenizer/renderer deployment path.'],
      'model_mode':a.model,'raw_output_records':len(pred_records)}
    (a.out/'run_manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':manifest['status'],'folds':fold_records,'seed_results':reports},indent=2))

if __name__=='__main__': main()
