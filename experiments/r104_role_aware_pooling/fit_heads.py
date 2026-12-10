#!/usr/bin/env python3
"""Fit R104's registered heads on fit data only; no evaluation or predictions."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, resource, sys, time, warnings
from collections import Counter
from pathlib import Path
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import joblib
import numpy as np
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from experiments.r104_role_aware_pooling.features import mark_mentions_by_surface_order, ordered_pair_features
MODEL_SHA='b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21'
TOKENIZER_SHA='be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037'
SEEDS=(17,29,43)

def sha(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def read_jsonl(path): return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
def mark_fact(fact):
    # The only inputs are raw text and the two supplied entity strings; ordering is read from surface offsets.
    import re
    entities=re.findall(r'r104_[0-9a-f]{12}',fact['text'])
    if len(entities)!=2 or entities[0]==entities[1]: raise ValueError('expected two entity mentions in fact text')
    marked=mark_mentions_by_surface_order(fact['text'],entities[0],entities[1])
    source_at=fact['text'].find(fact['source']); target_at=fact['text'].find(fact['target'])
    return marked, bool(source_at < target_at)
def run_encoder(texts,model_dir,batch_size,onnxruntime,tokenizer_type):
    model=Path(model_dir)/'onnx/model_quint8_avx2.onnx'; tokpath=Path(model_dir)/'tokenizer.json'
    if sha(model)!=MODEL_SHA or sha(tokpath)!=TOKENIZER_SHA: raise RuntimeError('pinned model/tokenizer hash mismatch')
    opts=onnxruntime.SessionOptions();opts.intra_op_num_threads=3;opts.inter_op_num_threads=1;opts.execution_mode=onnxruntime.ExecutionMode.ORT_SEQUENTIAL
    start=time.perf_counter(); session=onnxruntime.InferenceSession(str(model),sess_options=opts,providers=['CPUExecutionProvider']); tok=tokenizer_type.from_file(str(tokpath));tok.enable_truncation(max_length=128);init=time.perf_counter()-start
    inputs={i.name:i.type for i in session.get_inputs()};outname=session.get_outputs()[0].name
    bmean=[];bpair=[];token_s=onnx_s=pool_s=0.0
    for start_i in range(0,len(texts),batch_size):
        batch=texts[start_i:start_i+batch_size];t=time.perf_counter();enc=tok.encode_batch(batch);mx=max(len(x.ids) for x in enc)
        ids=np.zeros((len(enc),mx),np.int64);mask=np.zeros_like(ids);types=np.zeros_like(ids)
        for i,e in enumerate(enc):
            ids[i,:len(e.ids)]=e.ids;mask[i,:len(e.ids)]=e.attention_mask;types[i,:len(e.ids)]=e.type_ids
        token_s+=time.perf_counter()-t;feed={}
        for name,val in (('input_ids',ids),('attention_mask',mask),('token_type_ids',types)):
            if name in inputs:feed[name]=val if 'int64' in inputs[name] else val.astype(np.int32)
        t=time.perf_counter();hidden=session.run([outname],feed)[0];onnx_s+=time.perf_counter()-t
        t=time.perf_counter()
        for i,e in enumerate(enc):
            states=hidden[i,:len(e.ids)]
            active=np.asarray(e.attention_mask,dtype=bool)
            mean=states[active].mean(axis=0).astype(np.float32)
            # Marked spans are uniquely found in text; caller supplies them through token offset overlap below.
            text=batch[i];e1=text.find('[E1]');e2=text.find('[E2]')
            pair=ordered_pair_features(states,active,e.offsets,(e1,e1+4),(e2,e2+4))
            bmean.append(mean);bpair.append(pair)
        pool_s+=time.perf_counter()-t
    return np.stack(bmean),np.stack(bpair),{'session_tokenizer_init_seconds':init,'tokenizer_seconds':token_s,'onnx_seconds':onnx_s,'pooling_seconds':pool_s,'unique_text_count':len(texts)},session

def fit_pair(xrel,xdir,yrel,ydir,seed):
    outputs={};times={};warnings_by_head={}
    for label,y in [('relation',yrel),('source_first',ydir)]:
        model=LogisticRegression(C=1.0,max_iter=2000,class_weight=None,solver='lbfgs',random_state=seed)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always');t=time.perf_counter();model.fit(xrel if label=='relation' else xdir,y);times[label]=time.perf_counter()-t
        outputs[label]=model;warnings_by_head[label]=[str(w.message) for w in caught]
    return outputs,times,warnings_by_head

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--fit',type=Path,required=True);ap.add_argument('--model-dir',type=Path,required=True);ap.add_argument('--output-dir',type=Path,required=True);ap.add_argument('--batch-size',type=int,default=128);ap.add_argument('--runtime-deps',type=Path);ap.add_argument('--tokenizer-deps',type=Path);a=ap.parse_args()
    out=a.output_dir if a.output_dir.is_absolute() else ROOT/a.output_dir
    out.mkdir(parents=True,exist_ok=False)
    if a.runtime_deps:sys.path.append(str(a.runtime_deps))
    if a.tokenizer_deps:sys.path.insert(0,str(a.tokenizer_deps))
    import onnxruntime as ort
    from tokenizers import Tokenizer
    start=time.perf_counter();cpu_start=time.process_time();rows=read_jsonl(a.fit);read_s=time.perf_counter()-start
    facts=[];texts=[];yrel=[];ydir=[]
    for row in rows:
        for fact in row['facts']:
            marked,source_first=mark_fact(fact);facts.append(fact);texts.append(marked.text);yrel.append(fact['relation']);ydir.append(source_first)
    unique=list(dict.fromkeys(texts));idx={t:i for i,t in enumerate(unique)};inverse=np.fromiter((idx[t] for t in texts),dtype=np.int64,count=len(texts))
    yrel=np.asarray(yrel);ydir=np.asarray(ydir,dtype=bool)
    with threadpool_limits(limits=3):
        t=time.perf_counter();wv=TfidfVectorizer(analyzer='word',ngram_range=(1,2),dtype=np.float32);cv=TfidfVectorizer(analyzer='char',ngram_range=(2,5),dtype=np.float32)
        Xw=wv.fit_transform(texts);Xc=cv.fit_transform(texts);Xf=normalize(hstack((Xw,Xc),format='csr',dtype=np.float32),norm='l2',copy=False);sparse_s=time.perf_counter()-t
        Xmean_u,Xpair_u,encoder,session=run_encoder(unique,a.model_dir,a.batch_size,ort,Tokenizer);Xmean=Xmean_u[inverse];Xpair=Xpair_u[inverse]
        models={};fit_times={};fit_warnings={}
        for seed in SEEDS:
            for name,x in [('F',Xf),('B_mean',Xmean),('B_pair',Xpair)]:
                # These same feature matrices are passed to each independent head.
                pair,times,warns=fit_pair(x,x,yrel,ydir,seed);models[f'{name}_seed{seed}']=pair;fit_times[f'{name}_seed{seed}']=times;fit_warnings[f'{name}_seed{seed}']=warns
        for name,model in models.items():joblib.dump(model,out/f'{name}.joblib')
        joblib.dump({'word':wv,'character':cv},out/'sparse_vectorizers.joblib')
    report={
      'status':'FIT_ONLY_HEADS_TRAINED_NO_EVALUATION','fit_sha256':sha(a.fit),'manifest_sha256':sha(ROOT/'experiments/r104_role_aware_pooling/template_manifest_v3.json'),
      'script_sha256':sha(Path(__file__)),'model_sha256':sha(a.model_dir/'onnx/model_quint8_avx2.onnx'),'tokenizer_sha256':sha(a.model_dir/'tokenizer.json'),
      'clusters':len(rows),'facts':len(facts),'unique_marked_texts':len(unique),'relation_counts':dict(Counter(yrel.tolist())),
      'source_first_counts':dict(Counter(ydir.tolist())),'feature_dimensions':{'F':int(Xf.shape[1]),'B_mean':int(Xmean.shape[1]),'B_pair':int(Xpair.shape[1])},
      'read_seconds':read_s,'tfidf_seconds':sparse_s,'encoder':encoder,'fit_seconds':fit_times,'warnings':fit_warnings,
      'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'wall_seconds':time.perf_counter()-start,'process_cpu_seconds':time.process_time()-cpu_start,
      'cpu_model':platform.processor() or 'NOT_AVAILABLE','cpu_affinity':sorted(os.sched_getaffinity(0)),'onnxruntime':ort.__version__,'numpy':np.__version__,
      'heads':list(models),'no_dev_or_confirmation_read':True,'no_predictions_or_metrics_written':True
    }
    (out/'fit_profile.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__':main()
