#!/usr/bin/env python3
"""R27 slot-conditioned frozen DistilBERT H1 screen; train-only and exploratory."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,os,pathlib,platform,subprocess,sys,time
import numpy as np
import torch
from transformers import AutoModel,AutoTokenizer
from sklearn.linear_model import SGDClassifier
from threadpoolctl import threadpool_limits

SOURCE_SHA='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d'
SOURCE_BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
REV='12040accade4e8a0f71eabdb258fecc2e7e948be'
ART={'config.json':'69c94b0222d5d1f4b0ad027ca7416cdafb98378cbbb8305d0bf47c9365c60c83','tokenizer_config.json':'a025160ef0431f1a392f6f050c1310f4c5d9fb6f275932dbccba73c4d214bf10','vocab.txt':'07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3','tokenizer.json':'ce64fce797c24f68df90b40a3f74f579b336a493db14bd583fd520ea0d8c9a98','model.safetensors':'5e3f1108e3cb34ee048634875d8482665b65ac713291a7e32396fb18f6ff0063'}
SEEDS=(17,23,29)

def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def target(row):
    sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
    from cypher_ast import parse
    ast=parse(row['mr'])
    for match in ast['matches']:
        for node in match['nodes']:
            for cond in node['where']:cond[1]='<R27_VALUE_SLOT>'
    return json.dumps(ast,sort_keys=True,separators=(',',':'),ensure_ascii=False)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--input',required=True,type=pathlib.Path);ap.add_argument('--model-dir',required=True,type=pathlib.Path);ap.add_argument('--folds',required=True,type=pathlib.Path);ap.add_argument('--linear-run',required=True,type=pathlib.Path);ap.add_argument('--out',required=True,type=pathlib.Path);ap.add_argument('--registered-commit',required=True);a=ap.parse_args()
    repo=pathlib.Path(__file__).resolve().parents[2]
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
    if head!=a.registered_commit:raise SystemExit('COMMIT_MISMATCH '+head)
    if subprocess.check_output(['git','status','--porcelain'],cwd=repo,text=True).strip():raise SystemExit('DIRTY_CHECKOUT')
    if a.out.exists() and any(a.out.iterdir()):raise SystemExit('REFUSE_NONEMPTY_OUTPUT')
    for name,digest in ART.items():
        p=a.model_dir/name
        if sha(p.read_bytes())!=digest:raise SystemExit('MODEL_ARTIFACT_HASH_MISMATCH '+name)
    raw=a.input.read_bytes();blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    if sha(raw)!=SOURCE_SHA or blob!=SOURCE_BLOB:raise SystemExit('SOURCE_PIN_MISMATCH')
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline='')))
    if len(rows)!=2905:raise SystemExit('ROW_COUNT_MISMATCH')
    folds=json.loads(a.folds.read_text());base=json.loads((a.linear_run/'run_manifest.json').read_text());baseaudit=json.loads((a.linear_run/'independent_audit.json').read_text())
    if folds.get('status')!='FROZEN_TRAIN_ONLY_SLOT_FOLDS' or folds.get('input_column')!='nl_bracketed':raise SystemExit('FOLD_SCHEMA_MISMATCH')
    if base.get('registered_commit')!='354153d0266d3be457791abb6fee65cb6b5b5e64' or baseaudit.get('status')!='PASS_INDEPENDENT_SLOT_SCREEN_AUDIT' or baseaudit.get('H3_screen_decision')!='FAIL':raise SystemExit('BASELINE_AUDIT_MISMATCH')
    if base.get('source',{}).get('sha256')!=SOURCE_SHA or base.get('fold_file_sha256')!=sha(a.folds.read_bytes()):raise SystemExit('BASELINE_RUN_MISMATCH')
    rowix={r['id']:i for i,r in enumerate(rows)};labs=[target(r) for r in rows]
    basepred={}
    for line in (a.linear_run/'predictions.jsonl').read_text().splitlines():
        z=json.loads(line)
        if z['model']=='wfa_linear':basepred[z['seed'],z['row_id']]=z
    for f in folds['seeds']:
        for rid in f['validation_row_ids']:
            z=basepred.get((f['seed'],rid))
            if z is None or z['gold_skeleton_sha256']!=sha(labs[rowix[rid]].encode()):raise SystemExit('BASELINE_VALIDATION_MISMATCH')

    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    model_load_start=time.perf_counter()
    tokenizer=AutoTokenizer.from_pretrained(str(a.model_dir),local_files_only=True)
    encoder=AutoModel.from_pretrained(str(a.model_dir),local_files_only=True).eval().to('cpu')
    model_load_seconds=time.perf_counter()-model_load_start
    vecs=np.zeros((len(rows),768),dtype=np.float32);encode_seconds=0.0;batch=32
    with torch.inference_mode(),threadpool_limits(limits=1):
        for st in range(0,len(rows),batch):
            text=[r['nl_bracketed'] for r in rows[st:st+batch]]
            t=time.perf_counter();enc=tokenizer(text,padding=True,truncation=True,max_length=128,return_tensors='pt');out=encoder(**enc)
            vecs[st:st+len(text)]=out.last_hidden_state[:,0,:].cpu().numpy();encode_seconds+=time.perf_counter()-t
    allpred=[];timings=[];reports=[]
    with threadpool_limits(limits=1):
        for f in folds['seeds']:
            seed=f['seed'];tr=[rowix[x] for x in f['train_row_ids']];va=[rowix[x] for x in f['validation_row_ids']]
            classes=sorted({labs[i] for i in tr});class_id={x:j for j,x in enumerate(classes)}
            y=np.asarray([class_id[labs[i]] for i in tr],dtype=np.int64)
            X=vecs[tr].copy();X/=np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1e-12)
            clf=SGDClassifier(loss='log_loss',alpha=1e-5,max_iter=1000,tol=1e-4,random_state=seed)
            t=time.perf_counter();clf.fit(X,y);fit_seconds=time.perf_counter()-t
            V=vecs[va].copy();V/=np.maximum(np.linalg.norm(V,axis=1,keepdims=True),1e-12)
            pred=clf.predict(V)
            for ix,pid in zip(va,pred):
                bp=basepred[seed,rows[ix]['id']]
                allpred.append({'seed':seed,'row_id':rows[ix]['id'],'gold_skeleton_sha256':sha(labs[ix].encode()),'lexical_class_id':bp['predicted_label_id'],'lexical_skeleton_sha256':bp['predicted_skeleton_sha256'],'contextual_class_id':int(pid),'contextual_skeleton_sha256':sha(classes[int(pid)].encode()),'query_group_sha256':sha(rows[ix]['mr'].encode())})
            # Full one-row context→normalized-vector→linear-readout→label path.
            eval_rows=[rows[i] for i in va[:30]]
            def one(text):
                enc=tokenizer([text],padding=True,truncation=True,max_length=128,return_tensors='pt')
                z=encoder(**enc).last_hidden_state[:,0,:].cpu().numpy().astype(np.float32,copy=False)
                z/=max(float(np.linalg.norm(z)),1e-12);outid=int(clf.predict(z)[0]);return outid,classes[outid]
            with torch.inference_mode():
                for r in eval_rows[:3]:one(r['nl_bracketed'])
                for r in eval_rows:
                    ts=time.perf_counter_ns();pid,label=one(r['nl_bracketed']);elapsed=(time.perf_counter_ns()-ts)/1e6
                    expected=next(z for z in allpred if z['seed']==seed and z['row_id']==r['id'])
                    timings.append({'seed':seed,'row_id':r['id'],'latency_ms':elapsed,'prediction_matches_cached_batch':sha(label.encode())==expected['contextual_skeleton_sha256']})
            reports.append({'seed':seed,'train_rows':len(tr),'validation_rows':len(va),'classes':len({labs[i] for i in va}),'contextual_fit_seconds':fit_seconds,'converged':bool(clf.n_iter_<clf.max_iter),'epochs':int(clf.n_iter_)})
            print(json.dumps({'event':'seed_complete','seed':seed,'train_rows':len(tr),'validation_rows':len(va),'fit_seconds':fit_seconds,'epochs':int(clf.n_iter_)},sort_keys=True),flush=True)
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'predictions.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in allpred))
    (a.out/'contextual_batch1_timings.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in timings))
    cpu=next((z.split(':',1)[1].strip() for z in pathlib.Path('/proc/cpuinfo').read_text(errors='ignore').splitlines() if z.startswith('model name')),'UNKNOWN')
    manifest={'status':'TRAIN_ONLY_SLOT_CONTEXTUAL_H1_SCREEN','registered_commit':head,'source':{'sha256':sha(raw),'git_blob':blob,'bytes':len(raw)},'fold_file_sha256':sha(a.folds.read_bytes()),'baseline_archive':'results/zograscope_slot_structure_h3_20261205_r1','baseline_registered_commit':base['registered_commit'],'baseline_independent_audit':'PASS_INDEPENDENT_SLOT_SCREEN_AUDIT','baseline_method':'audited WFA-compatible linear one-state output readout','model_id':'distilbert/distilbert-base-uncased','model_revision':REV,'model_artifacts':ART,'checkpoint_bytes':(a.model_dir/'model.safetensors').stat().st_size,'readout':{'class':'sklearn.linear_model.SGDClassifier','loss':'log_loss','alpha':1e-5,'max_iter':1000,'tol':1e-4,'random_state':'fold seed','l2_normalized_features':True},'python':sys.version.split()[0],'platform':platform.platform(),'cpu_model':cpu,'cpu_count':os.cpu_count(),'torch':torch.__version__,'transformers':__import__('transformers').__version__,'tokenizers':__import__('tokenizers').__version__,'numpy':np.__version__,'scikit_learn':__import__('sklearn').__version__,'threads':1,'dtype':'float32','encoder_batch_size':batch,'max_length':128,'model_load_seconds':model_load_seconds,'encoder_seconds_all_2905_rows':encode_seconds,'embedding_dimension':768,'reports':reports,'batch1_timed_rows_per_seed':30,'batch1_warmup_calls_per_seed':3,'access_boundary':{'official_eval_members':False,'graph_dump':False,'raw_text_archived':False},'limitations':['train-only exploratory H1; validation was already used by H3','not H2 deployment evidence','per-method RSS and energy not measured']}
    (a.out/'run_manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'event':'run_complete','encoder_seconds_all_2905_rows':encode_seconds,'model_load_seconds':model_load_seconds,'reports':reports},indent=2),flush=True)

if __name__=='__main__':main()
