"""Registered WHiC train-only A/B/C fit with fixed development evaluation.

Payload-derived files are written only under /tmp/legacy-whic-train-dev/fit_attempt001.
The held-out test split is neither opened nor enumerated.
"""
from __future__ import annotations
import hashlib, io, json, os, platform, resource, statistics, time, warnings
from collections import Counter, defaultdict
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))

import numpy as np
import scipy, sklearn, torch, spacy, en_core_web_sm
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score, precision_recall_fscore_support
from transformers import AutoModel, AutoTokenizer

from experiments.natlog_h1.whic_provider_adapters import WHiCRow, WordNetNounProvider, exact_unique_token, locate_target_token, miniLM_pair_features, parse_whic_tsv_line

BASE=Path('/tmp/legacy-whic-train-dev')
RUN_TAG=os.environ.get('WHIC_FIT_RUN_TAG','fit_attempt001')
if not RUN_TAG.replace('_','').isalnum(): raise ValueError('WHIC_FIT_RUN_TAG must be a simple alphanumeric/underscore tag')
OUT=BASE/RUN_TAG
MODEL=Path('/tmp/legacy-minilm-1110a243/model.safetensors')
WN=Path('/tmp/legacy-wn30/dict')
SEEDS=(7301,7302,7303,7304,7305)
BOUND={'train':(1521231,'a504076cb1a35cebac32ea11bf6bd2984c58bb91','4055318b5ee5bde0fb3c240dd7f939840dd0fd88a4c58822242b8cbc47a10972',15623),
       'dev':(162799,'218291676128b058fb5553a89cb4e78d9274d597','48718ab116fdc3e47b97e5f0f80ee40086a3af918db022c3f50ad318f1e29186',1684)}
MODEL_SHA='53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db'
WN_HASHES={'index.noun':'a490d99d93d017bf4822fe2f0ffa51fd73911ce271dc7535fade21f8814b5a04','data.noun':'489f145e0f68877c0be5bd0eb4117adaaac52f38f6204eb8d85dbe2158b614cc'}

def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def pairkey(r): return tuple(sorted((r.target_left.casefold(),r.target_right.casefold())))

def source_rows(split):
    n,b,s,neligible=BOUND[split]; raw=(BASE/f'{split}.tsv').read_bytes()
    if (len(raw),blob(raw),sha(raw))!=(n,b,s): raise RuntimeError(f'{split} binding mismatch')
    rows=[parse_whic_tsv_line(line,i+1) for i,line in enumerate(raw.decode('utf-8').splitlines())]
    return rows,{'bytes':n,'git_blob':b,'sha256':s,'rows':len(rows),'parser_locatable_expected':neligible}

def locate_all(nlp, rows, indices):
    records=[]
    for i in indices:
        r=rows[i]; records.extend(((r.context_left,r.target_left),(r.context_right,r.target_right)))
    spans=[]
    for doc,(text,target) in zip(nlp.pipe((x[0] for x in records),batch_size=256),records):
        try:
            tok,status=locate_target_token(doc,target)
            spans.append((tok.idx,tok.idx+len(tok.text),tok.pos_,tok.lemma_.casefold(),status))
        except ValueError:
            # Match the registered eligibility policy: an unresolved target excludes its row.
            spans.append(None)
    return spans

def metric(y,p):
    cm=confusion_matrix(y,p,labels=[0,1])
    pr,rc,_,_=precision_recall_fscore_support(y,p,labels=[0,1],zero_division=0)
    return {'n':len(y),'accuracy':float(accuracy_score(y,p)),'macro_f1':float(f1_score(y,p,average='macro',labels=[0,1],zero_division=0)),
      'balanced_accuracy':float(balanced_accuracy_score(y,p)),'precision_0_1':[float(x) for x in pr],'recall_0_1':[float(x) for x in rc],
      'confusion_rows_gold0_gold1_cols_pred0_pred1':cm.tolist(),'predicted_counts':{str(i):int(sum(np.asarray(p)==i)) for i in (0,1)}}

def cluster_bootstrap(y,bp,cp,keys):
    unique=sorted(set(keys)); by={k:np.flatnonzero(np.asarray(keys)==k) for k in unique}; rng=np.random.Generator(np.random.PCG64(20261210)); ds=[]
    for _ in range(2000):
        sampled=rng.choice(len(unique),size=len(unique),replace=True); ix=np.concatenate([by[unique[j]] for j in sampled]); ds.append(float(np.mean(np.asarray(bp)[ix]==np.asarray(y)[ix])-np.mean(np.asarray(cp)[ix]==np.asarray(y)[ix])))
    return {'draws':len(ds),'seed':20261210,'unit':'unordered case-folded target pair, all rows retained','B_minus_C_accuracy_mean':float(np.mean(ds)),
      'percentile_95_interval':[float(np.quantile(ds,.025)),float(np.quantile(ds,.975))]}

def main():
    started=time.perf_counter(); warnings_list=[]
    for name,h in WN_HASHES.items():
        if sha((WN/name).read_bytes())!=h: raise RuntimeError(f'WordNet binding mismatch: {name}')
    if sha(MODEL.read_bytes())!=MODEL_SHA: raise RuntimeError('MiniLM weight binding mismatch')
    raw={s:source_rows(s) for s in ('train','dev')}; train,dev=raw['train'][0],raw['dev'][0]
    tg=defaultdict(list); dg=defaultdict(list)
    for i,r in enumerate(train):tg[pairkey(r)].append(i)
    for i,r in enumerate(dev):dg[pairkey(r)].append(i)
    overlap=set(tg)&set(dg)
    keep={s:[i for i,r in enumerate(raw[s][0]) if pairkey(r) not in overlap] for s in ('train','dev')}
    nlp=spacy.load('en_core_web_sm'); tokenizer=AutoTokenizer.from_pretrained('/tmp/legacy-minilm-1110a243',local_files_only=True)
    encoder=AutoModel.from_pretrained('/tmp/legacy-minilm-1110a243',local_files_only=True).eval()
    torch.set_num_threads(5); torch.set_num_interop_threads(1)
    spans={s:locate_all(nlp,raw[s][0],keep[s]) for s in ('train','dev')}
    eligible={s:[] for s in ('train','dev')}
    locator_counts={}
    for s in eligible:
        locatable=0
        for j,i in enumerate(keep[s]):
            a,b=spans[s][2*j],spans[s][2*j+1]
            if a is None or b is None: continue
            locatable+=1
            if a[2]=='NOUN' and b[2]=='NOUN': eligible[s].append((i,j))
        locator_counts[s]=locatable
    if locator_counts!={'train':15623,'dev':1684}: raise RuntimeError(f'locator-count gate mismatch: {locator_counts}')
    if not all(eligible[s] and {raw[s][0][i].label for i,j in eligible[s]}=={0,1} for s in eligible): raise RuntimeError('noun POS gate must retain both labels in each split')
    rows={s:[raw[s][0][i] for i,j in eligible[s]] for s in eligible}; labels={s:np.array([r.label for r in rows[s]],dtype=np.int64) for s in rows}
    selected_spans={s:[(z[0],z[1]) for i,j in eligible[s] for z in spans[s][2*j:2*j+2]] for s in eligible}
    allrows=rows['train']+rows['dev']; allspans=selected_spans['train']+selected_spans['dev']
    features=miniLM_pair_features(tokenizer,encoder,allrows,batch_size=32,max_length=128,target_spans=allspans)
    xtrain=features[:len(rows['train'])]; xdev=features[len(rows['train']):]
    docs=[f'{r.target_left} [TARGET] {r.context_left} [PAIR] {r.target_right} [TARGET] {r.context_right}' for r in rows['train']]
    v=TfidfVectorizer(ngram_range=(1,2),min_df=1,max_features=50000,sublinear_tf=True,dtype=np.float32)
    xct=v.fit_transform(docs); devdocs=[f'{r.target_left} [TARGET] {r.context_left} [PAIR] {r.target_right} [TARGET] {r.context_right}' for r in rows['dev']]; xcd=v.transform(devdocs)
    import joblib
    predictions={}; fitrecords={}; fitted_models={}
    from sklearn.linear_model import LogisticRegression
    for arm,xt,xv in [('B',xtrain,xdev),('C',xct,xcd)]:
      preds=[]; fitrecords[arm]=[]
      for seed in SEEDS:
        model=LogisticRegression(solver='saga',max_iter=2000,tol=1e-4,C=1.,random_state=seed)
        with warnings.catch_warnings(record=True) as caught:
          warnings.simplefilter('always'); model.fit(xt,labels['train'])
        warnings_list.extend(f'{arm}/{seed}: {w.category.__name__}: {w.message}' for w in caught)
        p=model.predict(xv).astype(np.int8); preds.append(p); fitted_models[(arm,seed)]=model
        coef=hashlib.sha256(np.asarray(model.coef_,dtype='<f8').tobytes()+np.asarray(model.intercept_,dtype='<f8').tobytes()).hexdigest()
        fitrecords[arm].append({'seed':seed,'n_iter':model.n_iter_.tolist(),'converged':bool(np.max(model.n_iter_)<2000),'coefficient_sha256':coef,'warning_count':len(caught),'metrics':metric(labels['dev'],p)})

      predictions[arm]=np.stack(preds)
    # A: noun-gated static WordNet relation, no learned fit.
    wn=WordNetNounProvider(WN); ap=[]; a_abstain=0
    for r in rows['dev']:
      ev=wn.classify(r.target_left,r.target_right)
      # parser has already gated noun status; source binary mapping is fixed in prereg.
      if ev.value in {'LEFT_ENTAILS_RIGHT','EQUIVALENT'}: ap.append(1)
      elif ev.value in {'RIGHT_ENTAILS_LEFT','NO_RELATION','OOV'}: ap.append(0)
      else: ap.append(0); a_abstain+=1
    ap=np.asarray(ap,dtype=np.int8)
    # Only create the payload-derived archive after successful fit and dev prediction.
    keys=[hashlib.sha256('\0'.join(pairkey(r)).encode()).hexdigest() for r in rows['dev']]
    predpath=Path('/tmp/legacy-whic-train-dev/dev_predictions_working.tsv')
    with predpath.open('w') as f:
      f.write('row_index\tgold\tpair_key_sha256\tA\tB7301\tB7302\tB7303\tB7304\tB7305\tC7301\tC7302\tC7303\tC7304\tC7305\n')
      for i,y in enumerate(labels['dev']): f.write('\t'.join(map(str,[i,int(y),keys[i],int(ap[i]),*[int(x[i]) for x in predictions['B']],*[int(x[i]) for x in predictions['C']]]))+'\n')
    dev_metrics={'A':metric(labels['dev'],ap),'A_abstentions_counted_wrong':a_abstain}
    for arm in ('B','C'): dev_metrics[arm+'_seed_mean']={k:float(np.mean([x['metrics'][k] for x in fitrecords[arm]])) for k in ('accuracy','macro_f1','balanced_accuracy')}
    feature_buffer=io.BytesIO(); np.save(feature_buffer,features); feature_bytes=feature_buffer.getvalue()
    report={'status':'PASS_DEVELOPMENT_FIT_GATE' if all(x['converged'] for a in fitrecords.values() for x in a) and all(len(set(x['coefficient_sha256'] for x in fitrecords[a]))>=2 for a in fitrecords) and time.perf_counter()-started<3600 else 'FAIL_OR_UNCERTAIN_DEVELOPMENT_FIT_GATE',
      'preregistration':'research/NATLOG_WHIC_H1_FIT_PREREGISTRATION_001_20261210.md','source_commit':'d3847c4009874017b39680d942755ebfcd0f6965','splits':{s:{**meta,'post_pair_exclusion':len(keep[s]),'parser_locatable_rows':locator_counts[s],'eligible_noun_rows':len(rows[s]),'label_counts':{str(i):int(sum(labels[s]==i)) for i in (0,1)}} for s,(_,meta) in raw.items()},
      'cross_split_pair_groups_removed':len(overlap),'fit_records':fitrecords,'dev_metrics':dev_metrics,'B_minus_C_cluster_bootstrap':cluster_bootstrap(labels['dev'],predictions['B'][0],predictions['C'][0],keys),
      'warnings':warnings_list,'feature_sha256':sha(feature_bytes),'dev_prediction_sha256':sha(predpath.read_bytes()),'seconds_total':time.perf_counter()-started,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
      'environment':{'python':platform.python_version(),'platform':platform.platform(),'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'torch':torch.__version__,'spacy':spacy.__version__,'spacy_model':en_core_web_sm.__version__,'cpu_threads':torch.get_num_threads(),'inter_op_threads':torch.get_num_interop_threads(),'device':'cpu','precision':'FP32'},
      'test_accessed':False,'test_fetched':False,'row_text_emitted':False,'models_and_payload_outputs_outside_git':True}
    OUT.mkdir(parents=True,exist_ok=False); (OUT/'models').mkdir()
    (OUT/'minilm_features.npy').write_bytes(feature_bytes)
    joblib.dump(v,OUT/'models/tfidf_vectorizer.joblib')
    for (arm,seed),model in fitted_models.items(): joblib.dump(model,OUT/f'models/{arm.lower()}_seed{seed}.joblib')
    (OUT/'dev_predictions.tsv').write_bytes(predpath.read_bytes()); predpath.unlink()
    report['artifact_sha256']={str(p.relative_to(OUT)):sha(p.read_bytes()) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='aggregate.json'}
    (OUT/'aggregate.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    (OUT/'warnings.txt').write_text('\n'.join(warnings_list)+'\n')
    print(json.dumps(report,indent=2,sort_keys=True))
    if report['status']!='PASS_DEVELOPMENT_FIT_GATE': raise SystemExit(1)

if __name__=='__main__': main()
