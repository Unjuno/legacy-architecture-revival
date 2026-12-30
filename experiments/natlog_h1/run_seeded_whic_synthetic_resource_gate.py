"""16k-pair, five-seed synthetic B/C resource gate for the stochastic solver."""
from __future__ import annotations
import hashlib, json, os, platform, random, resource, time, warnings
from pathlib import Path

import numpy as np
import torch
from sklearn.exceptions import ConvergenceWarning
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from transformers import AutoModel, AutoTokenizer

MODEL_DIR = Path('/tmp/legacy-minilm-1110a243')
WEIGHT_SHA = '53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db'
PAIRS = 16_000
SEEDS = (7301, 7302, 7303, 7304, 7305)
NOUNS = 'acorn artist basket captain desert engine farmer garden harbor island jacket kitten lantern market needle orchard planet quartz river saddle temple umbrella valley window xylophone yogurt zephyr'.split()
VERBS = 'visited measured collected described repaired observed carried designed explored followed compared noticed recorded'.split()


def make_rows():
    rng = random.Random(80422)
    rows = []
    for i in range(PAIRS):
        left, right, verb = rng.choice(NOUNS), rng.choice(NOUNS), rng.choice(VERBS)
        lc = f'Yesterday the {left} group {verb} several old objects near the northern location during the annual science meeting number {i}.'
        rc = f'This morning the {right} team {verb} many unusual items beside the quiet space before the public history lecture number {i}.'
        rows.append((lc, left, rc, right))
    return rows


def encode(rows, tokenizer, model):
    contexts = [x for row in rows for x in (row[0], row[2])]
    targets = [x for row in rows for x in (row[1], row[3])]
    vectors = np.empty((len(contexts), 384), dtype=np.float32)
    with torch.inference_mode():
        for lo in range(0, len(contexts), 32):
            texts, words = contexts[lo:lo+32], targets[lo:lo+32]
            spans=[]
            for text, word in zip(texts, words):
                start=text.casefold().find(word.casefold())
                if start < 0 or text.casefold().find(word.casefold(), start+1)>=0:
                    raise RuntimeError('synthetic target not unique')
                spans.append((start,start+len(word)))
            enc=tokenizer(texts,return_offsets_mapping=True,padding=True,truncation=True,max_length=128,return_tensors='pt')
            offsets=enc.pop('offset_mapping').cpu().numpy()
            hidden=model(**enc).last_hidden_state.cpu().numpy()
            for j,(a,b) in enumerate(spans):
                mask=(offsets[j,:,0]<b)&(offsets[j,:,1]>a)
                if not mask.any(): raise RuntimeError('target produced no subword')
                vectors[lo+j]=hidden[j,mask].mean(axis=0)
    pair=vectors.reshape(PAIRS,2,384).reshape(PAIRS,768)
    return pair


def head_fit(x, y, seed):
    model=LogisticRegression(solver='saga',max_iter=2000,tol=1e-4,C=1.0,random_state=seed)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter('always', ConvergenceWarning)
        t=time.perf_counter(); model.fit(x,y); elapsed=time.perf_counter()-t
    digest=hashlib.sha256(model.coef_.tobytes()+model.intercept_.tobytes()).hexdigest()
    return {'seed':seed,'seconds':elapsed,'iterations':int(model.n_iter_[0]),
            'converged':not any(issubclass(w.category,ConvergenceWarning) for w in ws),
            'finite':bool(np.isfinite(model.coef_).all()),'coefficient_sha256':digest}


def main():
    os.environ.update(OMP_NUM_THREADS='5',OPENBLAS_NUM_THREADS='5',MKL_NUM_THREADS='5')
    torch.set_num_threads(5); torch.set_num_interop_threads(1)
    total0=time.perf_counter(); rss0=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    weight=MODEL_DIR/'model.safetensors'
    weight_sha=hashlib.sha256(weight.read_bytes()).hexdigest()
    if weight_sha != WEIGHT_SHA: raise RuntimeError('MiniLM weight digest mismatch')
    load0=time.perf_counter(); tokenizer=AutoTokenizer.from_pretrained(MODEL_DIR,local_files_only=True,use_fast=True)
    encoder=AutoModel.from_pretrained(MODEL_DIR,local_files_only=True,use_safetensors=True).eval().cpu()
    load_s=time.perf_counter()-load0
    rows=make_rows(); feat0=time.perf_counter(); bx=encode(rows,tokenizer,encoder); feature_s=time.perf_counter()-feat0
    bx_sha=hashlib.sha256(bx.tobytes()).hexdigest()
    rng=np.random.default_rng(80423); y=np.tile(np.array([0,1],dtype=np.int8),PAIRS//2); rng.shuffle(y)
    b_fits=[head_fit(bx,y,seed) for seed in SEEDS]
    docs=[f'{lw} [TARGET] {lc} [PAIR] {rw} [TARGET] {rc}' for lc,lw,rc,rw in rows]
    cv=TfidfVectorizer(ngram_range=(1,2),min_df=1,max_features=50_000,sublinear_tf=True,dtype=np.float32)
    cx=cv.fit_transform(docs); c_fits=[head_fit(cx,y,seed) for seed in SEEDS]
    status=('PASS_SEEDED_SYNTHETIC_RESOURCE_GATE' if time.perf_counter()-total0 < 3600
            and all(r['converged'] and r['finite'] for r in b_fits+c_fits)
            and len({r['coefficient_sha256'] for r in b_fits})>=2
            and len({r['coefficient_sha256'] for r in c_fits})>=2 else 'FAIL_SEEDED_SYNTHETIC_RESOURCE_GATE')
    out={'status':status,'registered_plan':'research/NATLOG_PROVIDER_ADAPTER_AMENDMENT_005_20261210.md',
         'benchmark_data_accessed':False,'rows':PAIRS,'contexts':2*PAIRS,'fit_seeds':list(SEEDS),
         'context_seed':80422,'label_seed':80423,'model_weight_sha256':weight_sha,
         'miniLM_feature_seconds':feature_s,'feature_cache_bytes':int(bx.nbytes),'feature_cache_sha256':bx_sha,
         'miniLM_model_load_seconds':load_s,'B_saga_fits':b_fits,'C_tfidf_vocabulary_size':len(cv.vocabulary_),
         'C_sparse_shape':list(cx.shape),'C_saga_fits':c_fits,
         'total_wall_seconds':time.perf_counter()-total0,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
         'starting_peak_rss_kib':rss0,'environment':{'python':platform.python_version(),'numpy':np.__version__,'torch':torch.__version__,
           'sklearn':__import__('sklearn').__version__,'transformers':__import__('transformers').__version__,
           'device':'CPU','precision':'FP32','threads':5,'batch_contexts':32,'max_length':128},
         'limits':['synthetic contexts and random labels','not real WHiC convergence or quality',
                   'does not include parser, WordNet fallback or full answer path','resource projection only']}
    print(json.dumps(out,indent=2,sort_keys=True))
    if status!='PASS_SEEDED_SYNTHETIC_RESOURCE_GATE': raise SystemExit(1)

if __name__=='__main__': main()
