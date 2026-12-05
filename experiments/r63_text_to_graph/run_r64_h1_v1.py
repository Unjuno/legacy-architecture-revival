#!/usr/bin/env python3
"""Run frozen R64 role-conditioned MiniLM H1 development systems once."""
import argparse,hashlib,json,os,platform,random,resource,sys,time,warnings
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import joblib,numpy as np
from scipy.sparse import hstack
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits
import onnxruntime as ort
from tokenizers import Tokenizer
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'experiments/r63_text_to_graph'))
import run_development_h1_v1 as base
ROOT=Path(__file__).resolve().parents[2];REL=base.REL;SEEDS=(11,23,37);TRAIN_SHA='056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777';DEV_SHA='ddb1fe67d724d0b51b4b86510eb7cf1b3a150a7c6472ddc5806065f8902b4c20';MANIFEST=ROOT/'experiments/r63_text_to_graph/template_manifest_r64_v1.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def role_marks(f,first,second):
 text=f['text'];labels={first:'[E1]',second:'[E2]'}
 for e in sorted((first,second),key=lambda x:text.find(x),reverse=True):text=text.replace(e,labels[e])
 return text
def role_candidates(f):
 ents=base.entities_in_text(f['text']);return [role_marks(f,ents[0],ents[1]),role_marks(f,ents[1],ents[0])],ents
def parse_patterns(m):
 return ([base.compile_template(x,('p1','p2','p3'),REL) for x in m['rule_templates'][16:20]], [base.compile_template(x,('p','a','b'),REL) for x in m['query_templates'][16:20]])
def solve(edges,rule,queries):return base.execute(edges,rule,queries)
def joint_label(r,d):return f'{r}|{"source_first" if d else "source_second"}'
def goldfacts(rows):return [(f['relation'],base.mention_order(f['text'],f['source'],f['target'])) for r in rows for f in r['facts']]
def make_c_examples(rows):
 texts=[];labels=[]
 for row in rows:
  for f in row['facts']:
   cand,ents=role_candidates(f);first_is_source=(ents[0]==f['source'])
   texts.extend(cand);labels.extend([f['relation'] if first_is_source else 'NONE','NONE' if first_is_source else f['relation']])
 return texts,np.asarray(labels)
def c_decode(clf,scores):
 classes=list(clf.classes_);ni=classes.index('NONE');rels=[i for i,x in enumerate(classes) if x!='NONE'];out=[]
 for k in range(0,len(scores),2):
  pair=scores[k:k+2];margins=[max(float(x[i]) for i in rels)-float(x[ni]) for x in pair]
  if abs(margins[0]-margins[1])<1e-12:out.append({'relation':None,'source_first':None});continue
  ix=0 if margins[0]>margins[1] else 1;ri=max(rels,key=lambda i:float(pair[ix][i]))
  if pair[ix][ri]<=pair[ix][ni]:out.append({'relation':None,'source_first':None})
  else:out.append({'relation':str(classes[ri]),'source_first':ix==0})
 return out
def predictions_to_edges(row,preds):
 edges=[]
 for f,p in zip(row['facts'],preds):
  if p['relation'] is None or p['source_first'] is None:continue
  ens=base.entities_in_text(f['text']);s,t=(ens[0],ens[1]) if p['source_first'] else (ens[1],ens[0]);edges.append((p['relation'],s,t))
 return edges
def eval_method(rows,pred,rulep,queryp):
 out=[];edgeg=[];edgep=[];offset=0
 for row in rows:
  n=len(row['facts']);ps=pred[offset:offset+n];offset+=n
  rule=base.parse_rule(row['rule']['text'],rulep);qs=[base.parse_query(q['text'],queryp) for q in row['queries']];ans=solve(predictions_to_edges(row,ps),rule,qs);gold=[q['answer']=='TRUE' for q in row['queries']];out.append(float(np.mean([x==y for x,y in zip(ans,gold)])))
  for f,p in zip(row['facts'],ps):edgeg.append(joint_label(f['relation'],base.mention_order(f['text'],f['source'],f['target'])));edgep.append(joint_label(p['relation'],p['source_first']) if p['relation'] and p['source_first'] is not None else 'ABSTAIN')
 return {'cluster_accuracy':out,'answer_accuracy':float(np.mean(out)),'edge_macro_f1_8way':float(f1_score(edgeg,edgep,labels=[f'{r}|source_first' for r in REL]+[f'{r}|source_second' for r in REL],average='macro',zero_division=0)),'edge_exact_accuracy':float(np.mean(np.asarray(edgeg)==np.asarray(edgep)))}
def bootstrap(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);rng=np.random.default_rng(64161);v=[]
 for _ in range(10000):ix=rng.integers(0,x.shape[1],x.shape[1]);v.append(float(np.mean(x[:,ix])-np.mean(y[:,ix])))
 return {'mean_delta':float(np.mean(x)-np.mean(y)),'ci95_percentile':[float(np.quantile(v,.025)),float(np.quantile(v,.975))],'resamples':10000,'seed':64161,'unit':'paired_graph_cluster'}
def timed_paths(dev,models,cue,direction,wv,cv,session,tok,rp,qp,limit=200):
 out={};
 for name in ('A','F','B','C','O'):
  seeds=('fixed',) if name=='A' else ('gold',) if name=='O' else tuple(str(s) for s in SEEDS)
  for skey in seeds:
   lat=[]
   for row in dev[:limit]:
    t0=time.perf_counter();ps=[]
    for f in row['facts']:
     if name=='O':p={'relation':f['relation'],'source_first':base.mention_order(f['text'],f['source'],f['target'])}
     elif name=='A':
      r,d=base.cue_predict(f['text'],cue,direction);p={'relation':r,'source_first':d}
     elif name=='F':
      z,_=base.mark_entities(f['text']);x=normalize(hstack((wv.transform([z]),cv.transform([z])),format='csr',dtype=np.float32),norm='l2',copy=False);rr,dd=models[('F',int(skey))];p={'relation':str(rr.predict(x)[0]),'source_first':bool(dd.predict(x)[0])}
     elif name=='B':
      z,_=base.mark_entities(f['text']);v,_,_=base.embed_single(z,session,tok);rr,dd=models[('B',int(skey))];p={'relation':str(rr.predict(v)[0]),'source_first':bool(dd.predict(v)[0])}
     else:
      cands,_=role_candidates(f);v=np.concatenate([base.embed_single(z,session,tok)[0] for z in cands],axis=0);p=c_decode(models[('C',int(skey))],models[('C',int(skey))].decision_function(v))[0]
     ps.append(p)
    rule=base.parse_rule(row['rule']['text'],rp);qs=[base.parse_query(q['text'],qp) for q in row['queries']];edges=[(f['relation'],f['source'],f['target']) for f in row['facts']] if name=='O' else predictions_to_edges(row,ps);solve(edges,rule,qs);lat.append(time.perf_counter()-t0)
   out[f'{name}:{skey}']={'clusters':len(lat),'p50_ms':float(np.percentile(lat,50)*1000),'p95_ms':float(np.percentile(lat,95)*1000),'throughput_clusters_per_second':float(len(lat)/sum(lat)),'per_cluster_seconds':lat,'measurement':'descriptive single-process batch-1; includes feature input construction, encoder if applicable, classifier, graph/rule/query processing and decode; worker RSS is not route-isolated'}
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--development',required=True);p.add_argument('--model-dir',required=True);p.add_argument('--output-dir',required=True);a=p.parse_args();out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
 for n in ('predictions.jsonl','metrics.json','run_metadata.json'):
  if (out/n).exists():raise FileExistsError(out/n)
 if sha(a.train)!=TRAIN_SHA or sha(a.development)!=DEV_SHA:raise RuntimeError('registered data hash mismatch')
 train=read(a.train);dev=read(a.development);manifest=json.loads(MANIFEST.read_text());rp,qp=parse_patterns(manifest)
 with threadpool_limits(limits=3):
  tr=[f for r in train for f in r['facts']];dv=[f for r in dev for f in r['facts']];tr_text=[base.mark_entities(f['text'])[0] for f in tr];dv_text=[base.mark_entities(f['text'])[0] for f in dv];yr=np.asarray([f['relation'] for f in tr]);yd=np.asarray([base.mention_order(f['text'],f['source'],f['target']) for f in tr],bool)
  cue,direction,cue_meta=base.cue_fit(train,json.loads((ROOT/'experiments/r63_text_to_graph/template_manifest_v1.json').read_text()))
  wv=__import__('sklearn.feature_extraction.text',fromlist=['TfidfVectorizer']).TfidfVectorizer(analyzer='word',ngram_range=(1,2),dtype=np.float32);cv=__import__('sklearn.feature_extraction.text',fromlist=['TfidfVectorizer']).TfidfVectorizer(analyzer='char',ngram_range=(2,5),dtype=np.float32)
  Xw=wv.fit_transform(tr_text);Xc=cv.fit_transform(tr_text);Xf=normalize(hstack((Xw,Xc),format='csr',dtype=np.float32),norm='l2',copy=False);Df=normalize(hstack((wv.transform(dv_text),cv.transform(dv_text)),format='csr',dtype=np.float32),norm='l2',copy=False)
  ctrain,cy=make_c_examples(train);cdev=[];cdev_mentions=[]
  for f in dv:
   candidates,mentions=role_candidates(f);cdev.extend(candidates);cdev_mentions.append(mentions)
  all_text=tr_text+dv_text+ctrain+cdev;E,embedmeta,session,tok=base.embed(all_text,a.model_dir,batch_size=128,thread_count=3);ntr=len(tr_text);ndv=len(dv_text);nct=len(ctrain);Xb=E[:ntr];Db=E[ntr:ntr+ndv];Xcrole=E[ntr+ndv:ntr+ndv+nct];Dcrole=E[ntr+ndv+nct:]
  models={};fit_times={};warnings_by={};model_dir=out/'models';model_dir.mkdir(parents=True,exist_ok=True);artifacts=[]
  for seed in SEEDS:
   for name,X,labels in [('F',Xf,None),('B',Xb,None)]:
    modr=LogisticRegression(C=1.,max_iter=2000,class_weight=None,solver='lbfgs',random_state=seed);modd=LogisticRegression(C=1.,max_iter=2000,class_weight=None,solver='lbfgs',random_state=seed);t=time.perf_counter()
    with warnings.catch_warnings(record=True) as w:warnings.simplefilter('always');modr.fit(X,yr);modd.fit(X,yd)
    fit_times[f'{name}:{seed}']=time.perf_counter()-t;warnings_by[f'{name}:{seed}']=[str(x.message) for x in w];models[(name,seed)]=(modr,modd)
   modc=LogisticRegression(C=1.,max_iter=2000,class_weight=None,solver='lbfgs',random_state=seed);t=time.perf_counter()
   with warnings.catch_warnings(record=True) as w:warnings.simplefilter('always');modc.fit(Xcrole,cy)
   fit_times[f'C:{seed}']=time.perf_counter()-t;warnings_by[f'C:{seed}']=[str(x.message) for x in w];models[('C',seed)]=modc
  joblib.dump({'cue':dict(cue),'direction':direction},model_dir/'A.joblib');joblib.dump({'wv':wv,'cv':cv},model_dir/'F_vectorizers.joblib');artifacts=[]
  for name,model in [('F_vectorizers',{'wv':wv,'cv':cv})]:artifacts.append({'path':name+'.joblib','sha256':sha(model_dir/(name+'.joblib')),'bytes':(model_dir/(name+'.joblib')).stat().st_size})
  for (name,seed),model in models.items():
   file=f'{name.lower()}_seed{seed}.joblib';joblib.dump(model,model_dir/file);artifacts.append({'path':file,'sha256':sha(model_dir/file),'bytes':(model_dir/file).stat().st_size})
  A=[]
  for f in dv:
   r,d=base.cue_predict(f['text'],cue,direction);A.append({'relation':r,'source_first':d})
  # A already contains the normalized prediction dictionaries expected below.
  # Iterating those dictionaries as ``for r, d in A`` would silently unpack
  # their keys and pass strings into eval_method.
  allpred={'A':{'fixed':A},'F':{},'B':{},'C':{},'O':{}}
  for seed in SEEDS:
   for name,X in [('F',Df),('B',Db)]:
    rr,dd=models[(name,seed)];rp_,dp_=base.predict_heads(rr,dd,X);allpred[name][str(seed)]=[{'relation':str(r),'source_first':bool(d)} for r,d in zip(rp_,dp_)]
   scores=models[('C',seed)].decision_function(Dcrole);allpred['C'][str(seed)]=c_decode(models[('C',seed)],scores)
  systems={};systems['A']={'fixed':eval_method(dev,allpred['A']['fixed'],rp,qp)}
  for name in ('F','B','C'):
   for seed in SEEDS:systems.setdefault(name,{})[str(seed)]=eval_method(dev,allpred[name][str(seed)],rp,qp)
  O=[]
  for row in dev:
   rule=base.parse_rule(row['rule']['text'],rp);qs=[base.parse_query(q['text'],qp) for q in row['queries']];ans=solve([(f['relation'],f['source'],f['target']) for f in row['facts']],rule,qs);gold=[q['answer']=='TRUE' for q in row['queries']];O.append(float(np.mean([x==y for x,y in zip(ans,gold)])))
  systems['O']={'gold':{'cluster_accuracy':O,'answer_accuracy':float(np.mean(O))}}
  Am=np.asarray([systems['A']['fixed']['cluster_accuracy']]);mat={name:np.asarray([systems[name][str(seed)]['cluster_accuracy'] for seed in SEEDS]) for name in ('F','B','C')}
  deltas={f'C_minus_{n}':bootstrap(mat['C'],v) for n,v in [('A',Am),('B',mat['B']),('F',mat['F'])]}
  cmean=float(np.mean([systems['C'][str(s)]['answer_accuracy'] for s in SEEDS]));c_f1=float(np.mean([systems['C'][str(s)]['edge_macro_f1_8way'] for s in SEEDS]));oacc=systems['O']['gold']['answer_accuracy'];da=deltas['C_minus_A']
  if oacc!=1.:h1='NOT_RUN'
  elif cmean>=.90 and c_f1>=.85 and da['mean_delta']>=.03 and da['ci95_percentile'][0]>0:h1='PASS'
  elif cmean<.90 or c_f1<.85 or da['mean_delta']<.03 or da['ci95_percentile'][1]<=0:h1='FAIL'
  else:h1='UNCERTAIN'
  rec=[];offs=0
  for i,row in enumerate(dev):
   item={'cluster_id':row['cluster_id'],'gold_answers':[q['answer']=='TRUE' for q in row['queries']],'systems':{}}
   for name,seeds in allpred.items():
    for skey,flat in seeds.items():
     n=len(row['facts']);fs=flat[offs:offs+n];edges=predictions_to_edges(row,fs);rule=base.parse_rule(row['rule']['text'],rp);qs=[base.parse_query(q['text'],qp) for q in row['queries']]
     if name=='O':ans=solve([(f['relation'],f['source'],f['target']) for f in row['facts']],rule,qs)
     else:ans=solve(edges,rule,qs)
     item['systems'].setdefault(name,{})[skey]={'facts':fs,'answers':ans}
   # Persist the oracle diagnostic at per-example granularity too, so an
   # independent verifier can audit the executor and the ideal-representation
   # control from the same immutable prediction archive.
   rule=base.parse_rule(row['rule']['text'],rp);qs=[base.parse_query(q['text'],qp) for q in row['queries']]
   oracle_facts=[{'relation':f['relation'],'source_first':base.mention_order(f['text'],f['source'],f['target'])} for f in row['facts']]
   oracle_answers=solve([(f['relation'],f['source'],f['target']) for f in row['facts']],rule,qs)
   item['systems']['O']={'gold':{'facts':oracle_facts,'answers':oracle_answers}}
   rec.append(item);offs+=len(row['facts'])
  with (out/'predictions.jsonl').open('x') as f:
   for x in rec:f.write(json.dumps(x,sort_keys=True)+'\n')
  runtime=timed_paths(dev,models,cue,direction,wv,cv,session,tok,rp,qp)
  metrics={'status':'SCORED_NEEDS_INDEPENDENT_REPLAY','decisions':{'H1':h1},'per_system':systems,'paired_bootstrap':deltas,'adequacy':{'O_accuracy':oacc,'C_mean_accuracy':cmean,'C_mean_edge_macro_f1_8way':c_f1},'offline_seconds':{'miniLM_encoding':embedmeta,'head_fit':fit_times,'feature_counts':{'train_facts':len(tr),'dev_facts':len(dv),'C_train_candidate_rows':len(ctrain),'C_dev_candidate_rows':len(cdev)}},'training_warnings':warnings_by,'artifacts':artifacts,'evaluation':{'clusters':len(dev),'queries':9600,'seeds':list(SEEDS),'timing':runtime},'resource':{'energy':'NOT_MEASURED','peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'route_specific_serving_memory':'NOT_MEASURED; timing runs in the training process so peak RSS is not attributed to an individual route'},'limitations':'One synthetic generated task, four fresh template IDs, one encoder; no H2, H3, broad OOD, or historical cause.'}
  (out/'metrics.json').write_text(json.dumps(metrics,indent=2,sort_keys=True)+'\n')
  meta={'train_sha256':sha(a.train),'development_sha256':sha(a.development),'manifest_sha256':sha(MANIFEST),'runner_sha256':sha(Path(__file__)),'model_sha256':base.MODEL_SHA,'tokenizer_sha256':base.TOKENIZER_SHA,'python':sys.version,'platform':platform.platform(),'cpu_count':os.cpu_count(),'cpu_model':platform.processor() or 'NOT_AVAILABLE','numpy':np.__version__,'sklearn':__import__('sklearn').__version__,'onnxruntime':ort.__version__,'tokenizers':__import__('tokenizers').__version__,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'energy':'NOT_MEASURED'}
  (out/'run_metadata.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'status':'SCORED_NEEDS_INDEPENDENT_REPLAY','H1':h1,'systems':{n:{k:v['answer_accuracy'] for k,v in x.items()} for n,x in systems.items()},'C_minus_A':deltas['C_minus_A']},sort_keys=True))
if __name__=='__main__':main()
