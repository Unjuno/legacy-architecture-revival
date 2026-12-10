#!/usr/bin/env python3
"""Execute preregistered R63 development H1 systems A/F/B/O once."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, re, resource, sys, time, warnings
from collections import Counter, defaultdict
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import joblib
import numpy as np
import onnxruntime as ort
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits
from tokenizers import Tokenizer

ROOT=Path(__file__).resolve().parents[2]
REL=('contains','precedes','assigned_to','derived_from')
SEEDS=(11,23,37)
TRAIN_SHA='056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777'
DEV_SHA='2d8feaa5cdd94e68fa0a149293be60e899f3a3abe951e241dc52c2bb995b5bd8'
MANIFEST_SHA='3b09e1bf93565b8235fab5e1d22c22eb93b93d26f76afaca144ec4b08204e19b'
MODEL_SHA='b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21'
TOKENIZER_SHA='be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037'
MANIFEST=ROOT/'experiments/r63_text_to_graph/template_manifest_v1.json'
CLASSES=[f'{r}|source_first' for r in REL]+[f'{r}|source_second' for r in REL]
STOP=set('a an the in on at of for as by to from and or is are was were be been being this that it its with within according record records table data entry entries relation event item object unit artifact result output source ent'.split())

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()
def read_jsonl(path): return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
def mention_order(text,source,target):
 a=text.find(source);b=text.find(target)
 if a<0 or b<0 or a==b: raise ValueError(f'expected one source and target mention: {text}')
 return a<b
def entities_in_text(text,entities=None):
 candidates=re.findall(r'e[0-9a-f]{12}',text) if entities is None else entities
 found=sorted((text.find(e),e) for e in set(candidates) if text.find(e)>=0)
 if len(found)!=2 or found[0][0]==found[1][0]: raise ValueError(f'expected two distinct entities: {text}')
 return [e for _,e in found]
def mark_entities(text):
 order=entities_in_text(text)
 labels={order[0]:'[E1]',order[1]:'[E2]'}
 marked=text
 for e in sorted(order,key=lambda x:text.find(x),reverse=True): marked=marked.replace(e,labels[e])
 return marked,order

def lemma(t):
 if len(t)>4 and t.endswith('ies'): return t[:-3]+'y'
 if len(t)>5 and t.endswith('ing'): return t[:-3]
 if len(t)>4 and t.endswith('ed'): return t[:-2]
 if len(t)>3 and t.endswith('s'): return t[:-1]
 return t
def tokens(text): return [lemma(x) for x in re.findall(r'[a-z]+',text.lower()) if lemma(x) not in STOP]
def cue_fit(train,manifest):
 seen=set(); rel_count=Counter(); words=defaultdict(Counter); direction=Counter()
 for row in train:
  for f in row['facts']:
   key=(f['relation'],f['template_id'])
   if key in seen: continue
   seen.add(key); rel=f['relation']; rel_count[rel]+=1
   tmpl=manifest['fact_templates'][rel][f['template_id']]
   cleaned=re.sub(r'\{[ab]\}',' ',tmpl)
   for tok in set(tokens(cleaned)): words[tok][rel]+=1
   if mention_order(f['text'],f['source'],f['target']):direction['source_first']+=1
   else:direction['source_second']+=1
 cue={}
 for tok,c in words.items():
  ordered=c.most_common()
  if len(ordered)==1 or ordered[0][1]>ordered[1][1]:cue[tok]=ordered[0][0]
 d='source_first' if direction['source_first']>direction['source_second'] else 'source_second' if direction['source_second']>direction['source_first'] else None
 return cue,d,{'template_count':len(seen),'direction_templates':dict(direction),'cue_count':len(cue),'cue_mappings':cue}
def cue_predict(text,cue,direction):
 order=entities_in_text(text);clean=text
 for e in order: clean=clean.replace(e,' ')
 scores=Counter(cue[t] for t in tokens(clean) if t in cue)
 if not scores: return None,None
 ranked=scores.most_common()
 if len(ranked)>1 and ranked[0][1]==ranked[1][1]: return None,None
 return ranked[0][0], (direction=='source_first') if direction else None

def compile_template(template, fields, labels):
 p=re.escape(template)
 for name in fields:
  ph=re.escape('{'+name+'}')
  alt='|'.join(re.escape(x) for x in labels) if name.startswith('p') else r'e[0-9a-f]{12}'
  p=p.replace(ph,f'(?P<{name}>{alt})')
 return re.compile('^'+p+'$')
def compile_parsers(manifest):
 rules=[compile_template(t,('p1','p2','p3'),REL) for t in manifest['rule_templates'][8:12]]
 queries=[compile_template(t,('p','a','b'),REL) for t in manifest['query_templates'][8:12]]
 return rules,queries
def parse_rule(text,patterns):
 hits=[m for p in patterns if (m:=p.fullmatch(text))]
 if len(hits)!=1:return None
 return (hits[0]['p1'],hits[0]['p2'],hits[0]['p3'])
def parse_query(text,patterns):
 hits=[m for p in patterns if (m:=p.fullmatch(text))]
 if len(hits)!=1:return None
 g=hits[0].groupdict();return (g['p'],g['a'],g['b'])
def execute(edges,rule,queries):
 if rule is None or any(q is None for q in queries): return [False]*len(queries)
 b1,b2,head=rule
 first={(s,t) for r,s,t in edges if r==b1};second={(s,t) for r,s,t in edges if r==b2}
 closure={(head,s,t) for s,m in first for m2,t in second if m==m2}
 return [(p,a,b) in closure for p,a,b in queries]
def collect_facts(rows):
 out=[]
 for i,row in enumerate(rows):
  for f in row['facts']:
   marked,order=mark_entities(f['text']);source_first=mention_order(f['text'],f['source'],f['target'])
   out.append({'row':i,'cluster_id':row['cluster_id'],'text':f['text'],'marked':marked,'entities':row['entities'],
     'relation':f['relation'],'source_first':source_first,'source':f['source'],'target':f['target'],'template_id':f['template_id']})
 return out
def embed(texts,model_dir,batch_size=32,thread_count=3):
 model=Path(model_dir)/'onnx/model_quint8_avx2.onnx';tokpath=Path(model_dir)/'tokenizer.json'
 if sha(model)!=MODEL_SHA or sha(tokpath)!=TOKENIZER_SHA:raise RuntimeError('MiniLM asset checksum mismatch')
 opts=ort.SessionOptions();opts.intra_op_num_threads=thread_count;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 t=time.perf_counter();session=ort.InferenceSession(str(model),sess_options=opts,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(tokpath));tok.enable_truncation(max_length=128);init=time.perf_counter()-t
 names={x.name:x.type for x in session.get_inputs()};outname=session.get_outputs()[0].name;parts=[];token_s=run_s=0.
 unique_texts=list(dict.fromkeys(texts));unique_index={text:i for i,text in enumerate(unique_texts)}
 for start in range(0,len(unique_texts),batch_size):
  batch=unique_texts[start:start+batch_size];t=time.perf_counter();enc=tok.encode_batch(batch);mx=max(len(x.ids) for x in enc)
  ids=np.zeros((len(enc),mx),np.int64);mask=np.zeros_like(ids);types=np.zeros_like(ids)
  for i,e in enumerate(enc):ids[i,:len(e.ids)]=e.ids;mask[i,:len(e.ids)]=e.attention_mask;types[i,:len(e.ids)]=e.type_ids
  token_s+=time.perf_counter()-t;feed={}
  for k,v in [('input_ids',ids),('attention_mask',mask),('token_type_ids',types)]:
   if k in names:feed[k]=v if 'int64' in names[k] else v.astype(np.int32)
  t=time.perf_counter();z=session.run([outname],feed)[0];run_s+=time.perf_counter()-t
  if z.ndim!=3:raise RuntimeError(f'Expected token states, got {z.shape}')
  mk=mask[:,:,None].astype(z.dtype);pooled=(z*mk).sum(1)/np.maximum(mk.sum(1),1e-9)
  parts.append(pooled.astype(np.float32))
 unique_embeddings=np.concatenate(parts);inverse=np.fromiter((unique_index[text] for text in texts),dtype=np.int64,count=len(texts))
 return unique_embeddings[inverse],{'tokenizer_seconds':token_s,'onnx_seconds':run_s,'session_tokenizer_init_seconds':init,'input_text_count':len(texts),'unique_text_count':len(unique_texts)},session,tok

def sparse_features(train_texts,dev_texts):
 t=time.perf_counter();wv=TfidfVectorizer(analyzer='word',ngram_range=(1,2),dtype=np.float32);cv=TfidfVectorizer(analyzer='char',ngram_range=(2,5),dtype=np.float32)
 Xw=wv.fit_transform(train_texts);Xc=cv.fit_transform(train_texts);Xt=hstack((Xw,Xc),format='csr',dtype=np.float32);Xt=normalize(Xt,norm='l2',copy=False)
 Dw=hstack((wv.transform(dev_texts),cv.transform(dev_texts)),format='csr',dtype=np.float32);Dw=normalize(Dw,norm='l2',copy=False)
 return Xt,Dw,wv,cv,time.perf_counter()-t

def fit_heads(X,rel_y,dir_y,seed):
 mrel=LogisticRegression(C=1.0,max_iter=2000,class_weight=None,solver='lbfgs',random_state=seed)
 mdir=LogisticRegression(C=1.0,max_iter=2000,class_weight=None,solver='lbfgs',random_state=seed)
 with warnings.catch_warnings(record=True) as caught:
  warnings.simplefilter('always');t=time.perf_counter();mrel.fit(X,rel_y);mdir.fit(X,dir_y);elapsed=time.perf_counter()-t
 return mrel,mdir,elapsed,[str(w.message) for w in caught]
def predict_heads(mrel,mdir,X):return mrel.predict(X),mdir.predict(X).astype(bool)
def preds_to_edges(row,preds):
 edges=[]
 for f,p in zip(row['facts'],preds):
  r,sf=p['relation'],p['source_first']
  if r is None or sf is None: continue
  mention=entities_in_text(f['text']);source,target=(mention[0],mention[1]) if sf else (mention[1],mention[0])
  edges.append((r,source,target))
 return edges
def evaluate_predictions(train,dev,manifest,sys_predictions,rule_patterns,query_patterns):
 results={};gold_answers=[];parsed_counts=Counter();cluster_answer={}
 for i,row in enumerate(dev):
  parsed_rule=parse_rule(row['rule']['text'],rule_patterns)
  gold_rule=(row['rule']['body1'],row['rule']['body2'],row['rule']['head'])
  parsed_queries=[parse_query(q['text'],query_patterns) for q in row['queries']]
  gold_queries=[(q['predicate'],q['source'],q['target']) for q in row['queries']]
  parsed_counts['rules_total']+=1;parsed_counts['rules_correct']+=parsed_rule==gold_rule
  parsed_counts['queries_total']+=len(gold_queries);parsed_counts['queries_correct']+=sum(p==g for p,g in zip(parsed_queries,gold_queries))
 for system,seed_map in sys_predictions.items():
  if system=='O':continue
  results[system]={}
  for seed,pred_rows in seed_map.items():
   ans=[];clusters=[];facts_pred=[];facts_gold=[];offset=0
   for i,row in enumerate(dev):
    n=len(row['facts']);ps=pred_rows[offset:offset+n];offset+=n;facts_pred.extend(ps)
    facts_gold.extend({'relation':f['relation'],'source_first':mention_order(f['text'],f['source'],f['target'])} for f in row['facts'])
    pred_edges=preds_to_edges(row,ps);parsed_rule=parse_rule(row['rule']['text'],rule_patterns);parsed_queries=[parse_query(q['text'],query_patterns) for q in row['queries']]
    answers=execute(pred_edges,parsed_rule,parsed_queries);gold_answers_row=[q['answer']=='TRUE' for q in row['queries']]
    ans.extend([a==b for a,b in zip(answers,gold_answers_row)]);clusters.append(float(np.mean([a==b for a,b in zip(answers,gold_answers_row)])))
   rel_gold=[x['relation'] for x in facts_gold];rel_pred=[x['relation'] if x['relation'] is not None else 'ABSTAIN' for x in facts_pred]
   joint_gold=[f"{x['relation']}|{'source_first' if x['source_first'] else 'source_second'}" for x in facts_gold]
   joint_pred=[f"{x['relation']}|{'source_first' if x['source_first'] else 'source_second'}" if x['relation'] is not None and x['source_first'] is not None else 'ABSTAIN' for x in facts_pred]
   results[system][seed]={'fact_count':len(facts_gold),'edge_exact_accuracy':float(np.mean([a==b and c==d for a,b,c,d in zip([x['relation'] for x in facts_gold],[x['source_first'] for x in facts_gold],[x['relation'] for x in facts_pred],[x['source_first'] for x in facts_pred])])),'relation_accuracy':float(accuracy_score(rel_gold,rel_pred)),'relation_macro_f1':float(f1_score(rel_gold,rel_pred,labels=list(REL),average='macro',zero_division=0)),'orientation_accuracy':float(np.mean([x['source_first']==y['source_first'] for x,y in zip(facts_gold,facts_pred)])),'edge_macro_f1_8way':float(f1_score(joint_gold,joint_pred,labels=CLASSES,average='macro',zero_division=0)),'answer_count':len(ans),'answer_accuracy':float(np.mean(ans)),'cluster_accuracy':clusters,'answer_correct':ans}
   if system not in cluster_answer:cluster_answer[system]={}
   cluster_answer[system][seed]=clusters
  values=list(results[system].values());results[system]['mean']={k:float(np.mean([v[k] for v in values])) for k in ('edge_exact_accuracy','relation_accuracy','relation_macro_f1','orientation_accuracy','edge_macro_f1_8way','answer_accuracy')}
 return results,dict(parsed_counts),cluster_answer

def bootstrap_delta(a,b,seed=64311,n=10000):
 # a,b arrays [seed][cluster] with cluster accuracy per system
 rng=np.random.default_rng(seed);nseed=len(a);ncluster=len(a[0]);b=np.asarray(b);b=np.repeat(b,nseed,axis=0) if len(b)==1 else b;diff=[]
 for _ in range(n):
  idx=rng.integers(0,ncluster,ncluster)
  aa=np.mean([np.mean(np.asarray(a[s])[idx]) for s in range(nseed)])
  bb=np.mean([np.mean(np.asarray(b[s])[idx]) for s in range(nseed)])
  diff.append(aa-bb)
 return {'mean_delta':float(np.mean(np.mean(a,axis=0)-np.mean(b,axis=0))),'ci95_percentile':[float(np.quantile(diff,.025)),float(np.quantile(diff,.975))],'resamples':n,'seed':seed}

def timed_path(rows,system,seed,models,features,session,tokenizer,cue,direction,rule_patterns,query_patterns,limit=200):
 out=[];stage=Counter();times=[];n=min(limit,len(rows))
 for row in rows[:n]:
  t0=time.perf_counter();fact_preds=[];edges=[]
  for f in row['facts']:
   t=time.perf_counter()
   if system=='A':r,sf=cue_predict(f['text'],cue,direction)
   elif system=='F':
    marked,_=mark_entities(f['text']);x=hstack((models['wv'].transform([marked]),models['cv'].transform([marked])),format='csr',dtype=np.float32);x=normalize(x,norm='l2',copy=False);stage['feature_extract']+=time.perf_counter()-t
    t=time.perf_counter();r=str(models[seed][0].predict(x)[0]);sf=bool(models[seed][1].predict(x)[0]);stage['classification']+=time.perf_counter()-t
   elif system=='B':
    marked,_=mark_entities(f['text']);stage['feature_extract']+=time.perf_counter()-t
    t=time.perf_counter();vec,_,_=embed_single(marked,session,tokenizer);stage['classification_input']+=time.perf_counter()-t
    t=time.perf_counter();r=str(models[seed][0].predict(vec)[0]);sf=bool(models[seed][1].predict(vec)[0]);stage['classification']+=time.perf_counter()-t
   elif system=='O':r=f['relation'];sf=mention_order(f['text'],f['source'],f['target'])
   else:raise ValueError(system)
   if system=='A':stage['feature_extract']+=time.perf_counter()-t
   fact_preds.append({'relation':r,'source_first':sf})
  t=time.perf_counter();edges=preds_to_edges(row,fact_preds);stage['graph_construction']+=time.perf_counter()-t
  t=time.perf_counter();rule=parse_rule(row['rule']['text'],rule_patterns);queries=[parse_query(q['text'],query_patterns) for q in row['queries']];stage['query_rule_parse']+=time.perf_counter()-t
  t=time.perf_counter();ans=execute(edges,rule,queries);stage['executor_decode']+=time.perf_counter()-t
  elapsed=time.perf_counter()-t0;times.append(elapsed);out.append(ans)
 return {'clusters':n,'total_seconds':float(sum(times)),'throughput_clusters_per_second':float(n/sum(times)),'p50_ms':float(np.percentile(times,50)*1000),'p95_ms':float(np.percentile(times,95)*1000),'stage_seconds':dict(stage),'note':'descriptive first 200 clusters in preregistered order; includes all eight batch-one fact paths plus shared query/rule parse and executor','answers':out}
def embed_single(text,session,tok):
 enc=tok.encode(text);ids=np.array([enc.ids],np.int64);mask=np.array([enc.attention_mask],np.int64);types=np.array([enc.type_ids],np.int64)
 names={i.name:i.type for i in session.get_inputs()};feed={}
 for k,v in [('input_ids',ids),('attention_mask',mask),('token_type_ids',types)]:
  if k in names:feed[k]=v if 'int64' in names[k] else v.astype(np.int32)
 z=session.run([session.get_outputs()[0].name],feed)[0];mk=mask[:,:,None].astype(z.dtype);pooled=(z*mk).sum(1)/np.maximum(mk.sum(1),1e-9)
 return pooled.astype(np.float32),0.,0.

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--train',required=True);ap.add_argument('--dev',required=True);ap.add_argument('--model-dir',required=True);ap.add_argument('--output-dir',required=True);ap.add_argument('--offline-batch-size',type=int,default=128);a=ap.parse_args()
 out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
 for name in ('predictions.jsonl','metrics.json','run_metadata.json'):
  if (out/name).exists():raise FileExistsError(out/name)
 train_path=Path(a.train);dev_path=Path(a.dev)
 if sha(train_path)!=TRAIN_SHA or sha(dev_path)!=DEV_SHA or sha(MANIFEST)!=MANIFEST_SHA:raise RuntimeError('frozen input hash mismatch')
 train=read_jsonl(train_path);dev=read_jsonl(dev_path);manifest=json.loads(MANIFEST.read_text())
 with threadpool_limits(limits=3):
  tf=time.perf_counter();tr=collect_facts(train);dv=collect_facts(dev);prep_seconds=time.perf_counter()-tf
  tr_text=[x['marked'] for x in tr];dv_text=[x['marked'] for x in dv]
  yrel=np.array([x['relation'] for x in tr]);ydir=np.array([x['source_first'] for x in tr],dtype=bool)
  cue,direction,cue_meta=cue_fit(train,manifest);model_paths=[]
  cuepath=out/'models'/'cue_parser.json';cuepath.parent.mkdir(parents=True,exist_ok=True)
  if cuepath.exists():raise FileExistsError(cuepath)
  cuepath.write_text(json.dumps(cue_meta,indent=2,sort_keys=True)+'\n');model_paths.append({'path':str(cuepath.relative_to(out)),'bytes':cuepath.stat().st_size,'sha256':sha(cuepath)})
  Xf,Df,wv,cv,sparse_seconds=sparse_features(tr_text,dv_text)
  Xt,dt,session,tokenizer=embed(tr_text+dv_text,a.model_dir,batch_size=a.offline_batch_size,thread_count=3);Xb=Xt[:len(tr)];Db=Xt[len(tr):]
  systems={'A':{'deterministic':None},'F':{},'B':{}};raw=[];fit_times={'F':{},'B':{}};fit_warnings={'F':{},'B':{}}
  # Flat fact offsets preserve the input row/fact order.
  for seed in SEEDS:
   fm_rel,fm_dir,ft,fw=fit_heads(Xf,yrel,ydir,seed);fit_times['F'][str(seed)]=ft;fit_warnings['F'][str(seed)]=fw
   bm_rel,bm_dir,bt,bw=fit_heads(Xb,yrel,ydir,seed);fit_times['B'][str(seed)]=bt;fit_warnings['B'][str(seed)]=bw
   systems['F'][str(seed)]=(fm_rel,fm_dir);systems['B'][str(seed)]=(bm_rel,bm_dir)
   for method, pair in [('F',systems['F'][str(seed)]),('B',systems['B'][str(seed)])]:
    path=out/'models'/f'{method.lower()}_seed{seed}.joblib';path.parent.mkdir(exist_ok=True)
    if path.exists():raise FileExistsError(path)
    joblib.dump({'relation':pair[0],'source_first':pair[1]},path);model_paths.append({'path':str(path.relative_to(out)),'bytes':path.stat().st_size,'sha256':sha(path)})
   if seed==SEEDS[0]:
    vecpath=out/'models'/'sparse_vectorizers.joblib';joblib.dump({'word':wv,'character':cv},vecpath);model_paths.append({'path':str(vecpath.relative_to(out)),'bytes':vecpath.stat().st_size,'sha256':sha(vecpath)})
  # Prepare one prediction record per graph; common parser output is computed from text only.
  pred_by_system={'A':{'deterministic':[]},'F':{str(s):[] for s in SEEDS},'B':{str(s):[] for s in SEEDS},'O':{'gold':[]}}
  A_facts=[]
  for x in dv:A_facts.append(cue_predict(x['text'],cue,direction))
  for s in SEEDS:
   fr,fd=predict_heads(systems['F'][str(s)][0],systems['F'][str(s)][1],Df)
   br,bd=predict_heads(systems['B'][str(s)][0],systems['B'][str(s)][1],Db)
   pred_by_system['F'][str(s)]=[{'relation':str(r),'source_first':bool(d)} for r,d in zip(fr,fd)]
   pred_by_system['B'][str(s)]=[{'relation':str(r),'source_first':bool(d)} for r,d in zip(br,bd)]
  pred_by_system['A']['deterministic']=[{'relation':r,'source_first':d} for r,d in A_facts]
  rule_patterns,query_patterns=compile_parsers(manifest)
  records=[];offset=0
  for i,row in enumerate(dev):
   n=len(row['facts']);item={'cluster_id':row['cluster_id'],'parsed_rule':parse_rule(row['rule']['text'],rule_patterns),'parsed_queries':[parse_query(q['text'],query_patterns) for q in row['queries']],'gold_answers':[q['answer']=='TRUE' for q in row['queries']],'systems':{}}
   for sys_name,seedmap in pred_by_system.items():
    if sys_name=='O':
     item['systems']['O']={'gold':{'answers':execute([(f['relation'],f['source'],f['target']) for f in row['facts']],item['parsed_rule'],item['parsed_queries'])}}
    else:
     for skey,flat in seedmap.items():
      fp=flat[offset:offset+n]
      answers=execute(preds_to_edges(row,fp),item['parsed_rule'],item['parsed_queries'])
      item['systems'].setdefault(sys_name,{})[skey]={'facts':fp,'answers':answers}
   records.append(item);offset+=n
  rule_patterns,query_patterns=compile_parsers(manifest)
  metrics,parser_counts,cluster_answer=evaluate_predictions(train,dev,manifest,pred_by_system,rule_patterns,query_patterns)
  # Add the gold-structure O route, which uses parsed queries/rules and no fact extraction.
  O_correct=[];O_cluster=[]
  for row in dev:
   rule=parse_rule(row['rule']['text'],rule_patterns);queries=[parse_query(q['text'],query_patterns) for q in row['queries']]
   ans=execute([(f['relation'],f['source'],f['target']) for f in row['facts']],rule,queries);gold=[q['answer']=='TRUE' for q in row['queries']]
   O_correct.extend([x==y for x,y in zip(ans,gold)]);O_cluster.append(float(np.mean([x==y for x,y in zip(ans,gold)])))
  metrics['O']={'gold':{'fact_count':len(dv),'edge_exact_accuracy':1.0,'relation_accuracy':1.0,'relation_macro_f1':1.0,'orientation_accuracy':1.0,'edge_macro_f1_8way':1.0,'answer_count':len(O_correct),'answer_accuracy':float(np.mean(O_correct)),'cluster_accuracy':O_cluster,'answer_correct':O_correct}}
  Aclusters=np.array([cluster_answer['A']['deterministic']]);Fclusters=np.array([cluster_answer['F'][str(s)] for s in SEEDS]);Bclusters=np.array([cluster_answer['B'][str(s)] for s in SEEDS]);Oclusters=np.array([O_cluster])
  delta={'B_minus_A':bootstrap_delta(Bclusters,Aclusters[0:1]),'B_minus_F':bootstrap_delta(Bclusters,Fclusters),'B_minus_O':bootstrap_delta(Bclusters,Oclusters)}
  # Freeze the preregistered H1 decision before descriptive runtime timing.
  am=metrics['A']['mean'];bm=metrics['B']['mean'];oba=metrics['O']['gold']['answer_accuracy'];dba=delta['B_minus_A']
  readiness={'A_below_90_percent':am['answer_accuracy']<0.90,'O_exactly_100_percent':oba==1.0}
  if not readiness['A_below_90_percent'] or not readiness['O_exactly_100_percent']:
   h1='NOT_RUN'
  elif bm['edge_macro_f1_8way']>=0.85 and bm['answer_accuracy']>=0.90 and dba['mean_delta']>=0.03 and dba['ci95_percentile'][0]>0:
   h1='PASS'
  elif dba['mean_delta']<0.03 or dba['ci95_percentile'][1]<=0 or bm['edge_macro_f1_8way']<0.85 or bm['answer_accuracy']<0.90:
   h1='FAIL'
  else:h1='UNCERTAIN'
  decisions={'H1':h1,'readiness':readiness,'observed':{'A_answer_accuracy':am['answer_accuracy'],'B_answer_accuracy':bm['answer_accuracy'],'B_edge_macro_f1_8way':bm['edge_macro_f1_8way'],'B_minus_A':dba}}
  # Persist raw cluster-level predictions before optional timing, so a timing failure cannot erase the score.
  with (out/'predictions.jsonl').open('x') as f:
   for item in records:f.write(json.dumps(item,sort_keys=True)+'\n')
  runtime={}
  timing_models={'F':{'wv':wv,'cv':cv,**systems['F']},'B':systems['B']}
  # Reuse encoder session for batch-one serving measurements.
  try:
   for sys_name in ('A','F','B','O'):
    keys=('deterministic',) if sys_name=='A' else ('gold',) if sys_name=='O' else tuple(str(s) for s in SEEDS)
    for skey in keys:
     tm=timed_path(dev,sys_name,skey,timing_models[sys_name] if sys_name not in ('A','O') else {},Df if sys_name=='F' else Db,session,tokenizer,cue,direction,rule_patterns,query_patterns,limit=200)
     runtime[f'{sys_name}:{skey}']={k:v for k,v in tm.items() if k!='answers'}
  except Exception as e:
   runtime={'status':'TIMING_FAILED','error':repr(e),'scored_predictions_preserved':True}
  summary={'per_system':metrics,'paired_bootstrap_deltas':delta,'parser_counts':parser_counts,'runtime_descriptive_first_200':runtime,
    'offline_seconds':{'text_entity_preprocessing':prep_seconds,'tfidf_fit_transform':sparse_seconds,'minilm':dt,'head_fit':fit_times},'training_warnings':fit_warnings,
    'artifacts':model_paths,'complete_runtime_assets':{'B_minilm_onnx_bytes':(Path(a.model_dir)/'onnx/model_quint8_avx2.onnx').stat().st_size,'B_tokenizer_bytes':(Path(a.model_dir)/'tokenizer.json').stat().st_size,'B_onnx_sha256':MODEL_SHA,'B_tokenizer_sha256':TOKENIZER_SHA},'cue_parser':cue_meta,'decisions':decisions,'evaluation':{'clusters':len(dev),'fact_sentences':len(dv),'queries':sum(len(x['queries']) for x in dev),'models':['A','F','B','O'],'seeds':list(SEEDS)},'offline_embedding_batch_size':a.offline_batch_size,'status':'SCORED_NEEDS_INDEPENDENT_REPLAY'}
  (out/'metrics.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
  metadata={'train_sha256':sha(train_path),'development_sha256':sha(dev_path),'manifest_sha256':sha(MANIFEST),'generator_sha256':sha(ROOT/'experiments/r63_text_to_graph/generate_development_v1.py'),'verifier_sha256':sha(ROOT/'scripts/verify_r63_development_v1.py'),'runner_sha256':sha(Path(__file__)),'model_sha256':MODEL_SHA,'tokenizer_sha256':TOKENIZER_SHA,'python':sys.version,'platform':platform.platform(),'onnxruntime':ort.__version__,'numpy':np.__version__,'sklearn':__import__('sklearn').__version__,'joblib':joblib.__version__,'tokenizers':__import__('tokenizers').__version__,'cpu_count':os.cpu_count(),'cpu_model':platform.processor() or 'NOT_AVAILABLE','peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'clock_governor':'NOT_AVAILABLE','energy':'NOT_MEASURED'}
  (out/'run_metadata.json').write_text(json.dumps(metadata,indent=2,sort_keys=True)+'\n')
  print(json.dumps({'status':summary['status'],'metrics_path':str(out/'metrics.json'),'predictions_path':str(out/'predictions.jsonl'),'parser':parser_counts,'means':{k:(v['mean'] if 'mean' in v else v['gold']) for k,v in metrics.items()}},sort_keys=True))

if __name__=='__main__':main()
