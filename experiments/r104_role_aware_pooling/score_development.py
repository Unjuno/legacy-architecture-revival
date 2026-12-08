#!/usr/bin/env python3
"""Score frozen R104 systems on development only; confirmation is unsupported."""
from __future__ import annotations
import argparse, gzip, hashlib, json, os, platform, re, resource, sys, time
from collections import Counter, defaultdict
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import joblib
import numpy as np
from scipy.sparse import hstack
from sklearn.metrics import accuracy_score, f1_score
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from experiments.r104_role_aware_pooling.features import mark_mentions_by_surface_order, ordered_pair_features
REL=('contains','precedes','assigned_to','derived_from')
SEEDS=(17,29,43)
MODEL_SHA='b941bf19f1f1283680f449fa6a7336bb5600bdcd5f84d10ddc5cd72218a0fd21'
TOKENIZER_SHA='be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037'
MANIFEST=ROOT/'experiments/r104_role_aware_pooling/template_manifest_v3.json'
CLASSES=[f'{r}|{d}' for r in REL for d in ('source_first','source_second')]
STOP=set('a an the in on at of for as by to from and or is are was were be been being this that it its with within according record records table data entry entries relation event item object unit artifact result output source ent'.split())

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def read_jsonl(path):
 path=Path(path);opener=gzip.open if path.suffix=='.gz' else open
 with opener(path,'rt',encoding='utf-8') as handle:return [json.loads(x) for x in handle if x.strip()]
def sha_jsonl(path):
 path=Path(path);opener=gzip.open if path.suffix=='.gz' else open;h=hashlib.sha256()
 with opener(path,'rb') as handle:
  for block in iter(lambda:handle.read(1<<20),b''):h.update(block)
 return h.hexdigest()
def entities_in_text(text):
 found=re.findall(r'r104_[0-9a-f]{12}',text)
 if len(found)!=2 or found[0]==found[1]:raise ValueError('expected exactly two R104 entities in text')
 return found
def mention_order(text,source,target):
 a,b=text.find(source),text.find(target)
 if a<0 or b<0 or a==b:raise ValueError('source/target mention absent')
 return a<b
def lemma(t):
 if len(t)>4 and t.endswith('ies'):return t[:-3]+'y'
 if len(t)>5 and t.endswith('ing'):return t[:-3]
 if len(t)>4 and t.endswith('ed'):return t[:-2]
 if len(t)>3 and t.endswith('s'):return t[:-1]
 return t
def tokens(text):return [lemma(x) for x in re.findall(r'[a-z]+',text.lower()) if lemma(x) not in STOP]
def fit_cues(train,manifest):
 seen=set();words=defaultdict(Counter);direction=Counter()
 for row in train:
  for fact in row['facts']:
   key=(fact['relation'],fact['template_id'])
   if key in seen:continue
   seen.add(key);rel=fact['relation'];tmpl=manifest['fact_templates'][rel][fact['template_id']]
   for tok in set(tokens(re.sub(r'\{[ab]\}',' ',tmpl))):words[tok][rel]+=1
   direction['source_first' if mention_order(fact['text'],fact['source'],fact['target']) else 'source_second']+=1
 cue={}
 for tok,counts in words.items():
  top=counts.most_common()
  if len(top)==1 or top[0][1]>top[1][1]:cue[tok]=top[0][0]
 d='source_first' if direction['source_first']>direction['source_second'] else 'source_second' if direction['source_second']>direction['source_first'] else None
 return cue,d
def cue_predict(text,cue,direction):
 entities=entities_in_text(text);clean=text
 for e in entities:clean=clean.replace(e,' ')
 counts=Counter(cue[t] for t in tokens(clean) if t in cue);ranked=counts.most_common()
 if not ranked or len(ranked)>1 and ranked[0][1]==ranked[1][1]:return None,None
 return ranked[0][0],(direction=='source_first') if direction else None
def compile_template(template,fields):
 pattern=re.escape(template)
 for name in fields:
  placeholder=re.escape('{'+name+'}')
  value='|'.join(re.escape(x) for x in REL) if name.startswith('p') else r'r104_[0-9a-f]{12}'
  pattern=pattern.replace(placeholder,f'(?P<{name}>{value})')
 return re.compile('^'+pattern+'$')
def compile_parsers(manifest):
 return ([compile_template(t,('p1','p2','p3')) for t in manifest['rule_templates'][8:12]],
         [compile_template(t,('p','a','b')) for t in manifest['query_templates'][8:12]])
def parse_rule(text,patterns):
 hits=[m for p in patterns if (m:=p.fullmatch(text))]
 return (hits[0]['p1'],hits[0]['p2'],hits[0]['p3']) if len(hits)==1 else None
def parse_query(text,patterns):
 hits=[m for p in patterns if (m:=p.fullmatch(text))]
 if len(hits)!=1:return None
 g=hits[0].groupdict();return g['p'],g['a'],g['b']
def execute(edges,rule,queries):
 if rule is None or any(q is None for q in queries):return [False]*len(queries)
 b1,b2,head=rule
 left={(s,t) for r,s,t in edges if r==b1};right={(s,t) for r,s,t in edges if r==b2}
 closure={(head,s,t) for s,m in left for m2,t in right if m==m2}
 return [(p,a,b) in closure for p,a,b in queries]
def mark_fact(text):
 entities=entities_in_text(text)
 marked=mark_mentions_by_surface_order(text,entities[0],entities[1])
 return marked
def encode_unique(texts,model_dir,ort,Tokenizer,batch_size=128):
 model=Path(model_dir)/'onnx/model_quint8_avx2.onnx';tokpath=Path(model_dir)/'tokenizer.json'
 if sha(model)!=MODEL_SHA or sha(tokpath)!=TOKENIZER_SHA:raise RuntimeError('pinned MiniLM asset checksum mismatch')
 opts=ort.SessionOptions();opts.intra_op_num_threads=3;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 start=time.perf_counter();session=ort.InferenceSession(str(model),sess_options=opts,providers=['CPUExecutionProvider']);tok=Tokenizer.from_file(str(tokpath));tok.enable_truncation(max_length=128);init=time.perf_counter()-start
 names={i.name:i.type for i in session.get_inputs()};outname=session.get_outputs()[0].name
 means=[];pairs=[];token_s=onnx_s=pool_s=0.0
 for base in range(0,len(texts),batch_size):
  batch=texts[base:base+batch_size];t=time.perf_counter();enc=tok.encode_batch(batch);mx=max(len(e.ids) for e in enc)
  ids=np.zeros((len(enc),mx),np.int64);mask=np.zeros_like(ids);types=np.zeros_like(ids)
  for i,e in enumerate(enc):ids[i,:len(e.ids)]=e.ids;mask[i,:len(e.ids)]=e.attention_mask;types[i,:len(e.ids)]=e.type_ids
  token_s+=time.perf_counter()-t;feed={}
  for name,value in (('input_ids',ids),('attention_mask',mask),('token_type_ids',types)):
   if name in names:feed[name]=value if 'int64' in names[name] else value.astype(np.int32)
  t=time.perf_counter();hidden=session.run([outname],feed)[0];onnx_s+=time.perf_counter()-t
  t=time.perf_counter()
  for i,e in enumerate(enc):
   n=len(e.ids);states=hidden[i,:n];active=np.asarray(e.attention_mask,dtype=bool)
   means.append(states[active].mean(axis=0).astype(np.float32))
   text=batch[i];a=text.find('[E1]');b=text.find('[E2]')
   if a<0 or b<0:raise ValueError('surface ordered entity marker missing')
   pairs.append(ordered_pair_features(states,active,e.offsets,(a,a+4),(b,b+4)))
  pool_s+=time.perf_counter()-t
 return np.stack(means),np.stack(pairs),{'session_tokenizer_init_seconds':init,'tokenizer_seconds':token_s,'onnx_seconds':onnx_s,'pooling_seconds':pool_s,'unique_text_count':len(texts)},session,tok

def fact_predictions(rows,heads,vectorizers,cue,direction,model_dir,ort,Tokenizer):
 prep_start=time.perf_counter();facts=[]
 for row_i,row in enumerate(rows):
  for fact in row['facts']:
   text=fact['text'];marked=mark_fact(text)
   facts.append({'row':row_i,'fact':fact,'marked':marked.text})
 prep_s=time.perf_counter()-prep_start;texts=[x['marked'] for x in facts];unique=list(dict.fromkeys(texts));index={t:i for i,t in enumerate(unique)};inverse=np.fromiter((index[t] for t in texts),dtype=np.int64,count=len(texts))
 t=time.perf_counter();wv,cv=vectorizers['word'],vectorizers['character']
 Xf=normalize(hstack((wv.transform(texts),cv.transform(texts)),format='csr',dtype=np.float32),norm='l2',copy=False);sparse_s=time.perf_counter()-t
 mean_u,pair_u,enc_meta,session,tok=encode_unique(unique,model_dir,ort,Tokenizer);Xmean=mean_u[inverse];Xpair=pair_u[inverse]
 out={'A':{'deterministic':[]},'F':{},'B_mean':{},'B_pair':{}}
 for item in facts:
  relation,source_first=cue_predict(item['fact']['text'],cue,direction)
  out['A']['deterministic'].append({'relation':relation,'source_first':source_first})
 with threadpool_limits(limits=3):
  for seed in SEEDS:
   for system,X in [('F',Xf),('B_mean',Xmean),('B_pair',Xpair)]:
    pair=heads[f'{system}_seed{seed}']
    r=pair['relation'].predict(X);d=pair['source_first'].predict(X).astype(bool)
    out[system][str(seed)]=[{'relation':str(r[i]),'source_first':bool(d[i])} for i in range(len(facts))]
 return out,{'fact_preprocessing_seconds':prep_s,'dev_tfidf_transform_seconds':sparse_s,'encoder':enc_meta,'unique_marked_texts':len(unique),'dev_fact_count':len(facts)},session,tok

def edges_from_predictions(row,preds):
 edges=[]
 for fact,pred in zip(row['facts'],preds):
  rel,sf=pred['relation'],pred['source_first']
  if rel is None or sf is None:continue
  e=entities_in_text(fact['text']);source,target=(e[0],e[1]) if sf else (e[1],e[0]);edges.append((rel,source,target))
 return edges

def score_rows(rows,predictions,rule_patterns,query_patterns):
 outputs={};cluster_correct={};cluster_query_accuracy={};cluster_direction={};parser=Counter()
 for row in rows:
  rule=parse_rule(row['rule']['text'],rule_patterns);gold_rule=(row['rule']['body1'],row['rule']['body2'],row['rule']['head'])
  parser['rules_total']+=1;parser['rules_correct']+=rule==gold_rule
  queries=[parse_query(q['text'],query_patterns) for q in row['queries']]
  gold_queries=[(q['predicate'],q['source'],q['target']) for q in row['queries']]
  parser['queries_total']+=len(gold_queries);parser['queries_correct']+=sum(a==b for a,b in zip(queries,gold_queries))
 gold_rel=[];gold_dir=[]
 for row in rows:
  for fact in row['facts']:
   gold_rel.append(fact['relation']);gold_dir.append(mention_order(fact['text'],fact['source'],fact['target']))
 for system,seed_map in predictions.items():
  outputs[system]={};cluster_correct[system]={};cluster_query_accuracy[system]={};cluster_direction[system]={}
  for seed,flat in seed_map.items():
   rel_pred=[x['relation'] if x['relation'] is not None else 'ABSTAIN' for x in flat]
   dir_pred=[x['source_first'] for x in flat]
   joint_gold=[f'{r}|{"source_first" if d else "source_second"}' for r,d in zip(gold_rel,gold_dir)]
   joint_pred=[f'{p["relation"]}|{"source_first" if p["source_first"] else "source_second"}' if p['relation'] is not None and p['source_first'] is not None else 'ABSTAIN' for p in flat]
   answers=[];per_cluster=[];per_cluster_pair=[];per_cluster_direction=[];offset=0
   for row in rows:
    n=len(row['facts']);facts_pred=flat[offset:offset+n];offset+=n
    gold_directions=[mention_order(f['text'],f['source'],f['target']) for f in row['facts']]
    per_cluster_direction.append(float(np.mean([p['source_first']==g for p,g in zip(facts_pred,gold_directions)])))
    rule=parse_rule(row['rule']['text'],rule_patterns);queries=[parse_query(q['text'],query_patterns) for q in row['queries']]
    result=execute(edges_from_predictions(row,facts_pred),rule,queries);gold=[q['answer']=='TRUE' for q in row['queries']]
    correct=[a==b for a,b in zip(result,gold)];answers.extend(correct);per_cluster.append(float(np.mean(correct)));per_cluster_pair.append(float(all(correct)))
   outputs[system][seed]={
    'fact_count':len(gold_rel),'relation_accuracy':float(accuracy_score(gold_rel,rel_pred)),
    'relation_macro_f1':float(f1_score(gold_rel,rel_pred,labels=list(REL),average='macro',zero_division=0)),
    'direction_accuracy':float(np.mean([p==g for p,g in zip(dir_pred,gold_dir)])),
    'edge_exact_accuracy':float(np.mean([r==p and d==q for r,p,d,q in zip(gold_rel,rel_pred,gold_dir,dir_pred)])),
    'joint_edge_macro_f1':float(f1_score(joint_gold,joint_pred,labels=CLASSES,average='macro',zero_division=0)),
    'invalid_prediction_rate':float(np.mean([r=='ABSTAIN' or d is None for r,d in zip(rel_pred,dir_pred)])),
    'answer_count':len(answers),'answer_accuracy':float(np.mean(answers)),'exact_query_pair_accuracy':float(np.mean(per_cluster_pair)),'cluster_accuracy':per_cluster,'query_pair_correct':per_cluster_pair,'answer_correct':answers}
   cluster_correct[system][seed]=per_cluster_pair
   cluster_query_accuracy[system][seed]=per_cluster
   cluster_direction[system][seed]=per_cluster_direction
  vals=list(outputs[system].values())
  outputs[system]['mean']={k:float(np.mean([v[k] for v in vals])) for k in ('relation_accuracy','relation_macro_f1','direction_accuracy','edge_exact_accuracy','joint_edge_macro_f1','invalid_prediction_rate','answer_accuracy','exact_query_pair_accuracy')}
 return outputs,dict(parser),cluster_correct,cluster_query_accuracy,cluster_direction

def answer_strata(rows,cluster_correct,metric_name='exact_query_pair_accuracy'):
 result={}
 for system,seed_map in cluster_correct.items():
  result[system]={}
  for seed,values in seed_map.items():
   groups=defaultdict(list)
   for row,value in zip(rows,values):
    fact_signature=tuple((rel,tuple(sorted({f['template_id'] for f in row['facts'] if f['relation']==rel}))) for rel in REL)
    key={
     'schema_orientation':f"{row['schema_index']}:{row['orientation']}",
     'rule_template_id':row['rule']['template_id'],
     'query_template_ids':','.join(map(str,sorted(q['template_id'] for q in row['queries']))),
     'fact_template_lineage_signature':json.dumps(fact_signature,separators=(',',':')),
    }
    for name,label in key.items():groups[(name,label)].append(float(value))
   result[system][seed]={}
   for (name,label),items in sorted(groups.items()):
    result[system][seed].setdefault(name,{})[label]={'clusters':len(items),metric_name:float(np.mean(items))}
 return result

def oracle_predictions(rows,rule_patterns,query_patterns):
 out=[];answers_by_cluster=[];rule_good=query_good=0
 for row in rows:
  rule=parse_rule(row['rule']['text'],rule_patterns);gold_rule=(row['rule']['body1'],row['rule']['body2'],row['rule']['head']);rule_good+=rule==gold_rule
  queries=[parse_query(q['text'],query_patterns) for q in row['queries']];query_good+=sum(x==(q['predicate'],q['source'],q['target']) for x,q in zip(queries,row['queries']))
  edges=[(f['relation'],f['source'],f['target']) for f in row['facts']];ans=execute(edges,rule,queries);gold=[q['answer']=='TRUE' for q in row['queries']]
  correct=[a==b for a,b in zip(ans,gold)];answers_by_cluster.append(float(np.mean(correct)))
  out.append({'answers':ans})
 return out,answers_by_cluster,{'rules_total':len(rows),'rules_correct':rule_good,'queries_total':sum(len(r['queries']) for r in rows),'queries_correct':query_good}

def bootstrap_delta(a,b,seed=20261208,n=20000):
 a=np.asarray(a,dtype=float);b=np.asarray(b,dtype=float)
 if a.ndim==1:a=a[None,:]
 if b.ndim==1:b=b[None,:]
 if b.shape[0]==1 and a.shape[0]>1:b=np.repeat(b,a.shape[0],axis=0)
 rng=np.random.Generator(np.random.PCG64(seed));dif=np.empty(n,dtype=float);m=a.shape[1]
 for j in range(n):
  ix=rng.integers(0,m,m);dif[j]=np.mean(a[:,ix])-np.mean(b[:,ix])
 return {'mean_delta':float(np.mean(a)-np.mean(b)),'ci95_percentile':[float(np.quantile(dif,.025)),float(np.quantile(dif,.975))],'resamples':n,'pcg64_seed':seed}
def bootstrap_mean(values,seed=20261208,n=20000):
 values=np.asarray(values,dtype=float)
 if values.ndim==1:values=values[None,:]
 rng=np.random.Generator(np.random.PCG64(seed));means=np.empty(n,dtype=float);m=values.shape[1]
 for j in range(n):means[j]=float(np.mean(values[:,rng.integers(0,m,m)]))
 return {'mean':float(np.mean(values)),'ci95_percentile':[float(np.quantile(means,.025)),float(np.quantile(means,.975))],'resamples':n,'pcg64_seed':seed}
def bootstrap_noninferiority(bpair,a,f,seed=20261208,n=20000):
 bpair=np.asarray(bpair);a=np.asarray(a);f=np.asarray(f);rng=np.random.Generator(np.random.PCG64(seed));d=np.empty(n);m=bpair.shape[1]
 for j in range(n):
  ix=rng.integers(0,m,m);bp=float(np.mean(bpair[:,ix]));aa=float(np.mean(a[ix]));ff=float(np.mean(f[:,ix]));d[j]=bp-max(aa,ff)
 return {'mean_delta':float(np.mean(bpair)-max(np.mean(a),np.mean(f))),'ci95_percentile':[float(np.quantile(d,.025)),float(np.quantile(d,.975))],'resamples':n,'pcg64_seed':seed,'baseline':'max(A,F) per paired cluster bootstrap replicate'}

def runtime_first_200(rows,system,seed,heads,vectors,session,tok,cue,direction,rule_patterns,query_patterns):
 times=[];stage=Counter();wv,cv=vectors.get('word'),vectors.get('character')
 for row in rows[:200]:
  start=time.perf_counter();fp=[]
  for fact in row['facts']:
   if system=='O':
    r=fact['relation'];d=mention_order(fact['text'],fact['source'],fact['target'])
   elif system not in ('A',):
    t=time.perf_counter();marked=mark_fact(fact['text']);stage['entity_matching_and_marking']+=time.perf_counter()-t
   if system=='A':
    t=time.perf_counter();r,d=cue_predict(fact['text'],cue,direction);stage['cue_classification']+=time.perf_counter()-t
   elif system=='F':
    t=time.perf_counter();x=normalize(hstack((wv.transform([marked.text]),cv.transform([marked.text])),format='csr',dtype=np.float32),norm='l2',copy=False);stage['sparse_feature_extraction']+=time.perf_counter()-t
    t=time.perf_counter();route_heads=heads[f'F_seed{seed}'];r=str(route_heads['relation'].predict(x)[0]);d=bool(route_heads['source_first'].predict(x)[0]);stage['head_classification']+=time.perf_counter()-t
   elif system in ('B_mean','B_pair'):
    e=tok.encode(marked.text);ids=np.asarray([e.ids],np.int64);mask=np.asarray([e.attention_mask],np.int64);types=np.asarray([e.type_ids],np.int64)
    inputs={i.name:i.type for i in session.get_inputs()};feed={}
    for name,val in (('input_ids',ids),('attention_mask',mask),('token_type_ids',types)):
     if name in inputs:feed[name]=val if 'int64' in inputs[name] else val.astype(np.int32)
    t=time.perf_counter();z=session.run([session.get_outputs()[0].name],feed)[0][0];stage['onnx_encoder']+=time.perf_counter()-t
    t=time.perf_counter();active=np.asarray(e.attention_mask,dtype=bool);mean=z[:len(e.ids)][active].mean(axis=0).astype(np.float32)
    if system=='B_mean':x=mean[None,:]
    else:
     a=marked.text.find('[E1]');b=marked.text.find('[E2]');x=ordered_pair_features(z[:len(e.ids)],active,e.offsets,(a,a+4),(b,b+4))[None,:]
    stage['pooling']+=time.perf_counter()-t
    t=time.perf_counter();route_heads=heads[f'{system}_seed{seed}'];r=str(route_heads['relation'].predict(x)[0]);d=bool(route_heads['source_first'].predict(x)[0]);stage['head_classification']+=time.perf_counter()-t
   elif system=='O':r=fact['relation'];d=mention_order(fact['text'],fact['source'],fact['target'])
   else:raise ValueError(system)
   fp.append({'relation':r,'source_first':d})
  t=time.perf_counter()
  edges=[(f['relation'],f['source'],f['target']) for f in row['facts']] if system=='O' else edges_from_predictions(row,fp)
  stage['graph_construction']+=time.perf_counter()-t
  t=time.perf_counter();rule=parse_rule(row['rule']['text'],rule_patterns);queries=[parse_query(q['text'],query_patterns) for q in row['queries']];stage['rule_query_parse']+=time.perf_counter()-t
  t=time.perf_counter();execute(edges,rule,queries);stage['executor_and_answer_decode']+=time.perf_counter()-t
  times.append(time.perf_counter()-start)
 note='gold structured graph input to fixed executor; O is a diagnostic, not an operational raw-text route' if system=='O' else 'first 200 dev clusters, batch one, raw-text-to-answer path; descriptive runtime only'
 return {'clusters':len(times),'total_seconds':float(sum(times)),'p50_ms':float(np.percentile(times,50)*1000),'p95_ms':float(np.percentile(times,95)*1000),'throughput_clusters_per_second':float(len(times)/sum(times)),'stage_seconds':dict(stage),'note':note}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--fit',type=Path,required=True);ap.add_argument('--dev',type=Path,required=True);ap.add_argument('--profile-dir',type=Path,required=True);ap.add_argument('--model-dir',type=Path,required=True);ap.add_argument('--output-dir',type=Path,required=True);ap.add_argument('--runtime-deps',type=Path);ap.add_argument('--tokenizer-deps',type=Path);a=ap.parse_args()
 out=a.output_dir if a.output_dir.is_absolute() else ROOT/a.output_dir;out.mkdir(parents=True,exist_ok=False)
 run_start=time.perf_counter();cpu_start=time.process_time()
 if a.runtime_deps:sys.path.append(str(a.runtime_deps))
 if a.tokenizer_deps:sys.path.insert(0,str(a.tokenizer_deps))
 import onnxruntime as ort
 from tokenizers import Tokenizer
 fit=read_jsonl(a.fit);dev=read_jsonl(a.dev);manifest=json.loads(MANIFEST.read_text())
 profile_dir=a.profile_dir if a.profile_dir.is_absolute() else ROOT/a.profile_dir
 fit_profile=json.loads((profile_dir/'fit_profile.json').read_text())
 if sha_jsonl(a.fit)!=fit_profile.get('fit_sha256'):raise RuntimeError('fit input does not match trained head profile')
 if fit_profile.get('manifest_sha256')!=sha(MANIFEST):raise RuntimeError('manifest does not match fit profile')
 heads={};vectors=joblib.load(profile_dir/'sparse_vectorizers.joblib')
 for seed in SEEDS:
  for system in ('F','B_mean','B_pair'):heads[f'{system}_seed{seed}']=joblib.load(profile_dir/f'{system}_seed{seed}.joblib')
 cues,direction=fit_cues(fit,manifest);rule_patterns,query_patterns=compile_parsers(manifest)
 with threadpool_limits(limits=3):
  t=time.perf_counter();predictions,offline,session,tok=fact_predictions(dev,heads,vectors,cues,direction,a.model_dir,ort,Tokenizer);score_cost=time.perf_counter()-t
  metric_start=time.perf_counter()
  metrics,parser_counts,cluster_correct,cluster_query_accuracy,cluster_direction=score_rows(dev,predictions,rule_patterns,query_patterns)
  oracle,oracle_clusters,oracle_parser=oracle_predictions(dev,rule_patterns,query_patterns)
  metrics['O']={'gold':{'relation_accuracy':1.0,'direction_accuracy':1.0,'edge_exact_accuracy':1.0,'joint_edge_macro_f1':1.0,'invalid_prediction_rate':0.0,'answer_accuracy':float(np.mean(oracle_clusters)),'exact_query_pair_accuracy':float(np.mean([float(all(a==g for a,g in zip(o['answers'],[q['answer']=='TRUE' for q in row['queries']]))) for o,row in zip(oracle,dev)])),'answer_count':2*len(dev),'cluster_accuracy':oracle_clusters,'query_pair_correct':[float(all(a==g for a,g in zip(o['answers'],[q['answer']=='TRUE' for q in row['queries']]))) for o,row in zip(oracle,dev)]}}
  cluster_correct['O']={'gold':[float(all(a==g for a,g in zip(o['answers'],[q['answer']=='TRUE' for q in row['queries']]))) for o,row in zip(oracle,dev)]}
  cluster_query_accuracy['O']={'gold':oracle_clusters}
  cluster_direction['O']={'gold':[1.0]*len(dev)}
  a_cl=np.asarray(cluster_correct['A']['deterministic']);f_cl=np.asarray([cluster_correct['F'][str(s)] for s in SEEDS]);bm_cl=np.asarray([cluster_correct['B_mean'][str(s)] for s in SEEDS]);bp_cl=np.asarray([cluster_correct['B_pair'][str(s)] for s in SEEDS]);o_cl=np.asarray(oracle_clusters)
  bp_dir=np.asarray([cluster_direction['B_pair'][str(s)] for s in SEEDS]);bm_dir=np.asarray([cluster_direction['B_mean'][str(s)] for s in SEEDS])
  deltas={'B_pair_minus_A':bootstrap_delta(bp_cl,a_cl),'B_pair_minus_F':bootstrap_delta(bp_cl,f_cl),'B_pair_minus_B_mean':bootstrap_delta(bp_cl,bm_cl),'B_pair_minus_max_A_F':bootstrap_noninferiority(bp_cl,a_cl,f_cl),'H1b_B_pair_minus_B_mean_direction':bootstrap_delta(bp_dir,bm_dir)}
  confidence={}
  for system,seeds in cluster_correct.items():
   confidence[system]={}
   for metric,arr in [('exact_query_pair_accuracy',cluster_correct[system]),('answer_accuracy',cluster_query_accuracy[system]),('direction_accuracy',cluster_direction[system])]:
    confidence[system][metric]=bootstrap_mean(np.asarray(list(arr.values())))
  h1b=deltas['H1b_B_pair_minus_B_mean_direction'];h1b_decision='PASS' if h1b['mean_delta']>=0.05 and h1b['ci95_percentile'][0]>0 else 'FAIL' if h1b['ci95_percentile'][1]<=0 else 'UNCERTAIN'
  am=metrics['A']['mean']['exact_query_pair_accuracy'];bp=metrics['B_pair']['mean']['exact_query_pair_accuracy'];min_bp=min(metrics['B_pair'][str(s)]['exact_query_pair_accuracy'] for s in SEEDS);oa=metrics['O']['gold']['exact_query_pair_accuracy']
  ready={'oracle_100_percent':oa==1.0,'A_exact_pair_below_90_percent':am<0.90,'B_pair_mean_exact_pair_at_least_95_percent':bp>=0.95,'B_pair_each_seed_exact_pair_at_least_90_percent':min_bp>=0.90}
  readiness='PASS_DEVELOPMENT_ADEQUACY' if all(ready.values()) else 'NOT_RUN_INADEQUATE_ORACLE_OR_BASELINE'
  metric_wall=time.perf_counter()-metric_start
  records=[];offset=0
  for i,row in enumerate(dev):
   n=len(row['facts']);parsed_rule=parse_rule(row['rule']['text'],rule_patterns);parsed_queries=[parse_query(q['text'],query_patterns) for q in row['queries']]
   rec={'cluster_id':row['cluster_id'],'parsed_rule':parsed_rule,'parsed_queries':parsed_queries,'gold_answers':[q['answer']=='TRUE' for q in row['queries']],'systems':{}}
   for system,seeds in predictions.items():
    rec['systems'][system]={}
    keys=('deterministic',) if system=='A' else tuple(str(s) for s in SEEDS)
    for seed in keys:
     fp=seeds[seed][offset:offset+n];ans=execute(edges_from_predictions(row,fp),parsed_rule,parsed_queries)
     rec['systems'][system][seed]={'facts':fp,'answers':ans}
   rec['systems']['O']={'gold':{'answers':oracle[i]['answers']}}
   records.append(rec);offset+=n
  with (out/'predictions.jsonl').open('x') as f:
   for record in records:f.write(json.dumps(record,sort_keys=True)+'\n')
  timing={}
  models_for_timing={k:v for k,v in heads.items()}
  systems=('A','F','B_mean','B_pair','O')
  for system in systems:
   keys=('deterministic',) if system=='A' else ('gold',) if system=='O' else tuple(str(s) for s in SEEDS)
   for seed in keys:
    timing[f'{system}:{seed}']=runtime_first_200(dev,system,seed,models_for_timing,vectors,session,tok,cues,direction,rule_patterns,query_patterns)
  summary={'status':'SCORED_NEEDS_INDEPENDENT_REPLAY','development_readiness':readiness,'development_gates':ready,'per_system':metrics,'per_system_95_percentile_intervals':confidence,'paired_bootstrap_deltas':deltas,'H1b_development_diagnostic':{'status':h1b_decision,'criterion_mean_gain_at_least_5pp_and_lower_bound_above_zero':h1b['mean_delta']>=0.05 and h1b['ci95_percentile'][0]>0,'interpretation':'development diagnostic only; not a causal claim and does not pass H1a'},'primary_stratified_exact_query_pair_accuracy':answer_strata(dev,cluster_correct),'secondary_stratified_query_answer_accuracy':answer_strata(dev,cluster_query_accuracy,'answer_accuracy'),'parser_counts':parser_counts,'oracle_parser_counts':oracle_parser,'offline_and_scoring_cost':offline,'feature_prediction_wall_seconds':score_cost,'metric_and_bootstrap_wall_seconds':metric_wall,'runtime_first_200':timing,'fit_artifact_audit_sha256':sha(ROOT/'results/r104_fit_generation_20261208_attempt002/head_artifact_audit.json'),'evaluation':{'clusters':len(dev),'fact_sentences':sum(len(r['facts']) for r in dev),'queries':sum(len(r['queries']) for r in dev),'seeds':list(SEEDS),'bootstrap_resamples':20000,'bootstrap_seed':20261208}}
  (out/'metrics.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
  metadata={'fit_sha256':sha_jsonl(a.fit),'development_sha256':sha_jsonl(a.dev),'manifest_sha256':sha(MANIFEST),'runner_sha256':sha(Path(__file__)),'feature_helper_sha256':sha(ROOT/'experiments/r104_role_aware_pooling/features.py'),'fit_profile_sha256':sha(profile_dir/'fit_profile.json'),'model_sha256':sha(a.model_dir/'onnx/model_quint8_avx2.onnx'),'tokenizer_sha256':sha(a.model_dir/'tokenizer.json'),'python':sys.version,'platform':platform.platform(),'onnxruntime':ort.__version__,'numpy':np.__version__,'scikit_learn':__import__('sklearn').__version__,'tokenizers':__import__('tokenizers').__version__,'cpu_count':os.cpu_count(),'cpu_affinity':sorted(os.sched_getaffinity(0)),'cpu_model':platform.processor() or 'NOT_AVAILABLE','peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'process_cpu_seconds':time.process_time()-cpu_start,'total_run_wall_seconds':time.perf_counter()-run_start,'energy':'NOT_MEASURED','confirmation_read':False}
  (out/'run_metadata.json').write_text(json.dumps(metadata,indent=2,sort_keys=True)+'\n')
  print(json.dumps({'status':summary['status'],'readiness':readiness,'clusters':len(dev),'means':{k:v.get('mean',v.get('gold')) for k,v in metrics.items()}},sort_keys=True))
if __name__=='__main__':main()
