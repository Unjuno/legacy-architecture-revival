#!/usr/bin/env python3
"""R25 train-only MiniLM teacher to sparse attention-free student."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, resource, subprocess, sys, time, warnings
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax
from scipy.sparse import coo_matrix
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parents[2]
MANIFEST=ROOT/'experiments/r25_fewrel_distillation/source_manifest.json'
R22=ROOT/'results/fewrel_hdc_20261205_r1/train_only.json'
R23=ROOT/'results/fewrel_positional_hdc_20261205_r1/train_only.json'
R24=ROOT/'results/fewrel_minilm_hdc_20261205_r1/train_only.json'
MODEL_MANIFEST=ROOT/'experiments/r18_minilm_h1/model_manifest_v1.json'
SEED=25012025; BOOT_SEED=25012026; P=32768; WORD_P=16384
MODULE_IMPORTED=time.perf_counter()

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(Path(p).read_bytes())
def git_blob(b): return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def id_hash(ids): return sha_bytes('\n'.join(sorted(ids)).encode())

def render(item):
    tok=item['tokens']; h=item['h'][2][0]; t=item['t'][2][0]
    hs,he=min(h),max(h)+1; ts,te=min(t),max(t)+1
    if max(hs,ts)<min(he,te): raise ValueError('overlapping entity spans')
    out=[]
    for i,w in enumerate(tok):
        if i==hs: out.append('[HEAD]')
        if i==ts: out.append('[TAIL]')
        out.append(str(w))
        if i+1==he: out.append('[/HEAD]')
        if i+1==te: out.append('[/TAIL]')
    return ' '.join(out)

def load_rows(path):
    d=json.loads(Path(path).read_text()); rows={}
    for rel,items in sorted(d.items()):
        rows[rel]=[render(x) for x in items]
    return rows

def source_splits(rows, excluded):
    train=[]; test=[]
    for rel in sorted(rows):
        eligible=[i for i in range(len(rows[rel])) if f'{rel}:{i}' not in excluded]
        ranked=sorted(eligible,key=lambda i: hashlib.sha256(f'{SEED}|{rel}:{i}'.encode()).digest())
        cut=int(len(ranked)*.8)
        train += [(rel,i) for i in ranked[:cut]]
        test += [(rel,i) for i in ranked[cut:]]
    return train,test

def hash_features(text):
    words=text.lower().split(); feats=[]
    for n in range(2,6):
        feats.extend(('w'+str(n)+':'+' '.join(words[i:i+n]),1.0) for i in range(len(words)-n+1))
    chars=' '.join(words)
    for n in range(3,6):
        feats.extend(('c'+str(n)+':'+chars[i:i+n],.5) for i in range(len(chars)-n+1))
    acc={}
    for f,w in feats:
        d=hashlib.sha256(f.encode()).digest(); base=int.from_bytes(d[:8],'little')
        col=base%WORD_P if f[0]=='w' else WORD_P+base%WORD_P
        acc[col]=acc.get(col,0.0)+w*(1.0 if d[8]&1 else -1.0)
    norm=np.sqrt(sum(v*v for v in acc.values())) or 1.0
    return {k:v/norm for k,v in acc.items() if v}

def sparse_matrix(texts):
    rr=[];cc=[];vv=[]
    for i,s in enumerate(texts):
        for j,v in hash_features(s).items(): rr.append(i);cc.append(j);vv.append(v)
    return coo_matrix((np.asarray(vv,np.float32),(rr,cc)),shape=(len(texts),P)).tocsr()

def fit_soft(X,Q):
    n,k=Q.shape
    def fg(flat):
        Z=flat[:P*k].reshape(k,P); b=flat[P*k:]
        logits=np.asarray(X@Z.T)+b
        probs=softmax(logits,axis=1)
        loss=float(np.mean(np.logaddexp.reduce(logits,axis=1)-np.sum(Q*logits,axis=1)) + .5e-4*np.sum(Z*Z))
        d=(probs-Q)/n
        gZ=np.asarray(d.T@X)+1e-4*Z
        gb=d.sum(axis=0)
        return loss,np.concatenate([gZ.ravel(),gb]),
    x0=np.zeros(k*P+k,np.float64)
    result=minimize(lambda x: fg(x)[:2],x0,jac=True,method='L-BFGS-B',options={'maxiter':100,'ftol':1e-8,'gtol':1e-5,'maxls':20})
    Z=result.x[:P*k].reshape(k,P).astype(np.float32);b=result.x[P*k:].astype(np.float32)
    return Z,b,{'success':bool(result.success),'message':str(result.message),'iterations':int(result.nit),'objective':float(result.fun),'gradient_inf_norm':float(np.max(np.abs(result.jac)))}

def predict_student(X,Z,b): return np.asarray(X@Z.T)+b

def embed(texts,model_dir):
    sys.path.insert(0,str(ROOT/'experiments/r18_minilm_h1'));import run_candidate as r18
    mm=json.loads(MODEL_MANIFEST.read_text());arts=r18.download_assets(model_dir,mm)
    import onnxruntime as ort
    from tokenizers import Tokenizer
    opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
    t=time.perf_counter();sess=ort.InferenceSession(str(model_dir/'onnx/model_quint8_avx2.onnx'),sess_options=opts,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(model_dir/'tokenizer.json'));init=time.perf_counter()-t
    with threadpool_limits(limits=1): E,ts,es=r18.embed_texts(texts,tok,sess,batch_size=32)
    return E,arts,{'session_init_seconds':init,'tokenization_seconds':ts,'encoder_seconds':es,'batch_size':32,'ort_threads':1}

def evaluate_worker(kind, rep, result_dir, data_path, model_dir):
    result_dir=Path(result_dir); meta=json.loads((result_dir/'model.json').read_text()); rows=load_rows(data_path); ev=[tuple(x.split(':',1)) for x in meta['evaluation_ids']]; texts=[rows[r][int(i)] for r,i in ev]
    t0=time.perf_counter()
    with threadpool_limits(limits=1):
        if kind=='teacher':
            E,_,_=embed(texts,Path(model_dir));m=np.load(result_dir/'teacher_head.npz');logits=E@m['coef'].T+m['intercept'];pred=np.argmax(logits,axis=1)
        else:
            X=sparse_matrix(texts);m=np.load(result_dir/f'{kind}.npz');pred=np.argmax(predict_student(X,m['coef'],m['intercept']),axis=1)
    elapsed=time.perf_counter()-t0
    out={'kind':kind,'replicate':rep,'elapsed_seconds':elapsed,'pre_path_corpus_load_seconds':max(0.0,t0-MODULE_IMPORTED),'n':len(texts),'predictions':pred.tolist(),'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'python':platform.python_version()}
    print(json.dumps(out,separators=(',',':')))

def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path);p.add_argument('--model-dir',type=Path,default=Path('/tmp/legacy_r18_minilm_model'));p.add_argument('--output-dir',type=Path);p.add_argument('--worker',nargs=3,metavar=('KIND','REP','DIR'));a=p.parse_args()
    if a.worker:
        evaluate_worker(a.worker[0],int(a.worker[1]),Path(a.worker[2]),a.data,a.model_dir);return
    if not a.data: p.error('--data required')
    if not a.output_dir: p.error('--output-dir required')
    out=a.output_dir;out.mkdir(parents=True,exist_ok=False)
    src=json.loads(MANIFEST.read_text());data_bytes=a.data.read_bytes()
    if git_blob(data_bytes)!=src['train_blob_sha1'] or sha_bytes(data_bytes)!=src['train_sha256']: raise RuntimeError('dataset source mismatch')
    if sha_file(MODEL_MANIFEST)!=src['model_manifest_sha256']:raise RuntimeError('pinned teacher manifest mismatch')
    for q in (R22,R23,R24):
        if not q.exists(): raise RuntimeError(f'missing previous result {q}')
    for q,k in ((R22,'r22_archive_sha256'),(R23,'r23_archive_sha256'),(R24,'r24_archive_sha256')):
        if sha_file(q)!=src[k]:raise RuntimeError(f'previous archive mismatch: {q.name}')
    d22=json.loads(R22.read_text());d23=json.loads(R23.read_text());d24=json.loads(R24.read_text())
    excluded=set(d22['source_instances'])|set(d23['source_ids'])|set(d24['source_ids'])
    rows=load_rows(a.data); tr,ev=source_splits(rows,excluded)
    if set(tr)&set(ev) or len(tr)<1000 or len(ev)<500: raise RuntimeError('split integrity or size failure')
    rels=sorted(rows); lab={r:i for i,r in enumerate(rels)}; y=np.array([lab[r] for r,i in tr],np.int64); ye=np.array([lab[r] for r,i in ev],np.int64)
    all_ids=tr+ev; texts=[rows[r][i] for r,i in all_ids]
    E,arts,encode_t=embed(texts,a.model_dir); ntr=len(tr); Et=E[:ntr];Ee=E[ntr:]
    # Five relation-stratified deterministic folds; every OOF target comes from a head that excluded that row.
    fold=np.empty(ntr,np.int8)
    for c,r in enumerate(rels):
        ix=np.flatnonzero(y==c);ranked=sorted(ix,key=lambda z:hashlib.sha256(f'{SEED+1}|{tr[z][0]}:{tr[z][1]}'.encode()).digest())
        for j,z in enumerate(ranked):fold[z]=j%5
    oof=np.zeros((ntr,len(rels)),np.float32);fold_info=[]
    for f in range(5):
        fit=fold!=f;held=fold==f
        clf=LogisticRegression(C=.1,solver='lbfgs',max_iter=300,random_state=SEED)
        with threadpool_limits(limits=1):
            with warnings.catch_warnings(record=True) as ws:
                warnings.simplefilter('always');clf.fit(Et[fit],y[fit]);oof[held]=clf.predict_proba(Et[held])
        fold_info.append({'fold':f,'fit_n':int(fit.sum()),'heldout_n':int(held.sum()),'iterations':clf.n_iter_.tolist(),'warnings':[str(w.message) for w in ws]})
    teacher=LogisticRegression(C=.1,solver='lbfgs',max_iter=300,random_state=SEED)
    with threadpool_limits(limits=1):
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter('always');teacher.fit(Et,y)
    teacher_warnings=[str(w.message) for w in ws]
    tl=Ee@teacher.coef_.T+teacher.intercept_;tp=np.argmax(tl,axis=1)
    X=sparse_matrix([rows[r][i] for r,i in tr]);Xe=sparse_matrix([rows[r][i] for r,i in ev])
    tfit=time.perf_counter()
    with threadpool_limits(limits=1): Z,b,optim=fit_soft(X,oof)
    soft_fit_s=time.perf_counter()-tfit
    slog=predict_student(Xe,Z,b);sp=np.argmax(slog,axis=1)
    hard=LogisticRegression(C=.1,solver='lbfgs',max_iter=300,random_state=SEED)
    with threadpool_limits(limits=1):
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter('always');hard.fit(X,y)
    hard_warnings=[str(w.message) for w in ws]
    hp=hard.predict(Xe)
    np.savez_compressed(out/'teacher_head.npz',coef=teacher.coef_.astype(np.float32),intercept=teacher.intercept_.astype(np.float32))
    np.savez_compressed(out/'student_distilled.npz',coef=Z,intercept=b)
    np.savez_compressed(out/'student_hard.npz',coef=hard.coef_.astype(np.float32),intercept=hard.intercept_.astype(np.float32))
    (out/'model.json').write_text(json.dumps({'evaluation_ids':[f'{r}:{i}' for r,i in ev],'relations':rels},indent=2)+'\n')
    metadata={'feature_dimensions':P,'word_hash_dimensions':WORD_P,'char_hash_dimensions':P-WORD_P,'feature_hash':'SHA-256 64-bit modulo signed bit; see runner.py','normalization':'per-example L2','classes':rels,'numeric_precision':'float32 coefficients, float32 sparse input'}
    (out/'inference_metadata.json').write_text(json.dumps(metadata,sort_keys=True,separators=(',',':'))+'\n')
    ids22=set(d22['source_instances']);ids23=set(d23['source_ids']);ids24=set(d24['source_ids'])
    if any(x in ids22|ids23|ids24 for x in [f'{r}:{i}' for r,i in all_ids]):raise RuntimeError('prior-ID leakage')
    import onnxruntime as ort
    from tokenizers import __version__ as tokenizers_version
    import scipy,sklearn
    cpu='unknown'
    try:
        for line in Path('/proc/cpuinfo').read_text().splitlines():
            if line.lower().startswith('model name'):cpu=line.split(':',1)[1].strip();break
    except Exception:pass
    res={'protocol':'R25 preregistered train-only FewRel sparse distillation','audit':'PENDING_INDEPENDENT_REPLAY','source_manifest_sha256':sha_file(MANIFEST),'dataset_sha256':sha_bytes(data_bytes),'dataset_git_blob_sha1':git_blob(data_bytes),'r22_archive_sha256':sha_file(R22),'r23_archive_sha256':sha_file(R23),'r24_archive_sha256':sha_file(R24),'excluded_ids_sha256':id_hash(excluded),'train_ids':[f'{r}:{i}' for r,i in tr],'evaluation_ids':[f'{r}:{i}' for r,i in ev],'fold_id':[int(z) for z in fold],'fold_records':fold_info,'teacher_fit_warnings':teacher_warnings,'hard_fit_warnings':hard_warnings,'oof_probability_sha256':sha_bytes(oof.tobytes()),'train_count':len(tr),'evaluation_count':len(ev),'relation_count':len(rels),'predictions':{'teacher':tp.tolist(),'student_distilled':sp.tolist(),'student_hard':hp.tolist()},'accuracy':{'teacher':float(np.mean(tp==ye)),'student_distilled':float(np.mean(sp==ye)),'student_hard':float(np.mean(hp==ye))},'soft_optimizer':optim,'soft_fit_seconds':soft_fit_s,'feature_extraction_seconds':encode_t,'model_artifacts':arts,'serialized_bytes':{k:(out/f'{k}.npz').stat().st_size for k in ['teacher_head','student_distilled','student_hard']},'inference_metadata_bytes':(out/'inference_metadata.json').stat().st_size,'environment':{'python':platform.python_version(),'platform':platform.platform(),'machine':platform.machine(),'cpu_model':cpu,'logical_cpus':os.cpu_count(),'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'onnxruntime':ort.__version__,'tokenizers':tokenizers_version,'numeric_precision':'float32 embeddings/features/weights; float64 L-BFGS internal solve','batch_size':32,'ort_threads':1,'threadpool_limit':1},'runner_sha256':sha_file(Path(__file__))}
    (out/'train_only.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
    # Cold isolated subprocesses: each includes process startup, load, tokenization/feature hashing, and prediction.
    bench=[]
    for kind in ('teacher','student_distilled'):
        for rep in range(5):
            cmd=[sys.executable,str(Path(__file__).resolve()),'--worker',kind,str(rep),str(out),'--data',str(a.data),'--model-dir',str(a.model_dir)]
            wall0=time.perf_counter();q=subprocess.run(cmd,capture_output=True,text=True,check=True);wall=time.perf_counter()-wall0
            item=json.loads(q.stdout.strip().splitlines()[-1]);item['python_start_to_exit_seconds']=wall;item['end_to_end_path_seconds']=max(0.0,wall-item['pre_path_corpus_load_seconds']);item['elapsed_seconds']=item['end_to_end_path_seconds'];bench.append(item)
    (out/'cold_benchmark.json').write_text(json.dumps(bench,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'teacher':res['accuracy']['teacher'],'student_distilled':res['accuracy']['student_distilled'],'student_hard':res['accuracy']['student_hard'],'evaluation_n':len(ev),'benchmark_repetitions':len(bench)}))

if __name__=='__main__': main()
