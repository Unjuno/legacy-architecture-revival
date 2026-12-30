#!/usr/bin/env python3
"""Independent model-output and statistic replay for R64 H1."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
import joblib,numpy as np
from scipy.sparse import hstack
from sklearn.metrics import f1_score
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r63_text_to_graph'))
import run_development_h1_v1 as b
REL=b.REL;SEEDS=(11,23,37)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def role_marks(f,source,target):
 text=f['text']
 for e,label in sorted(((source,'[E1]'),(target,'[E2]')),key=lambda z:text.find(z[0]),reverse=True):text=text.replace(e,label)
 return text
def candidates(f):
 e=b.entities_in_text(f['text']);return [role_marks(f,e[0],e[1]),role_marks(f,e[1],e[0])],e
def decode(clf,scores):
 cs=list(clf.classes_);ni=cs.index('NONE');ri=[i for i,x in enumerate(cs) if x!='NONE'];out=[]
 for j in range(0,len(scores),2):
  z=scores[j:j+2];mg=[max(float(row[i]) for i in ri)-float(row[ni]) for row in z]
  if abs(mg[0]-mg[1])<1e-12:out.append((None,None));continue
  k=0 if mg[0]>mg[1] else 1;best=max(ri,key=lambda i:float(z[k][i]));out.append((None,None) if z[k][best]<=z[k][ni] else (str(cs[best]),k==0))
 return out
def edges(row,preds):
 out=[]
 for f,(r,d) in zip(row['facts'],preds):
  if r is None or d is None:continue
  e=b.entities_in_text(f['text']);s,t=(e[0],e[1]) if d else (e[1],e[0]);out.append((r,s,t))
 return out
def patterns(man):return ([b.compile_template(t,('p1','p2','p3'),REL) for t in man['rule_templates'][16:20]],[b.compile_template(t,('p','a','b'),REL) for t in man['query_templates'][16:20]])
def answer_rows(rows,preds,rp,qp):
 ans=[];clusters=[];eg=[];ep=[]
 for row,pp in zip(rows,preds):
  rule=b.parse_rule(row['rule']['text'],rp);qs=[b.parse_query(q['text'],qp) for q in row['queries']];aa=b.execute(edges(row,pp),rule,qs);gold=[q['answer']=='TRUE' for q in row['queries']];ans.extend(aa);clusters.append(float(np.mean(np.asarray(aa)==gold)))
  for f,(rr,dd) in zip(row['facts'],pp):glabel=f"{f['relation']}|{'source_first' if b.mention_order(f['text'],f['source'],f['target']) else 'source_second'}";plabel=f"{rr}|{'source_first' if dd else 'source_second'}" if rr is not None and dd is not None else 'ABSTAIN';eg.append(glabel);ep.append(plabel)
 return {'answers':ans,'cluster_accuracy':clusters,'accuracy':float(np.mean(np.asarray(ans)==np.asarray([q['answer']=='TRUE' for r in rows for q in r['queries']]))),'edge_macro_f1_8way':float(f1_score(eg,ep,labels=[f'{r}|source_first' for r in REL]+[f'{r}|source_second' for r in REL],average='macro',zero_division=0)),'edge_exact_accuracy':float(np.mean(np.asarray(eg)==np.asarray(ep)))}
def boot(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);rng=np.random.default_rng(64161);v=[]
 for _ in range(10000):ix=rng.integers(0,x.shape[1],x.shape[1]);v.append(float(np.mean(x[:,ix])-np.mean(y[:,ix])))
 return {'mean_delta':float(np.mean(x)-np.mean(y)),'ci95_percentile':[float(np.quantile(v,.025)),float(np.quantile(v,.975))]}
def main():
 p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--development',required=True);p.add_argument('--run',required=True);p.add_argument('--report',required=True);p.add_argument('--model-dir',required=True);a=p.parse_args();run=Path(a.run);train=read(a.train);dev=read(a.development);saved=read(run/'predictions.jsonl');man=json.loads(Path('experiments/r63_text_to_graph/template_manifest_r64_v1.json').read_text());rp,qp=patterns(man);errors=[];artifact=run/'models'
 # Independent reconstruction of the frozen text inputs and representations.
 tr=[f for r in train for f in r['facts']];dv=[f for r in dev for f in r['facts']];tt=[b.mark_entities(f['text'])[0] for f in tr];dt=[b.mark_entities(f['text'])[0] for f in dv]
 ct=[]
 for f in tr:ct.extend(candidates(f)[0])
 cd=[]
 for f in dv:cd.extend(candidates(f)[0])
 with threadpool_limits(limits=3):
  E,_,_,_=b.embed(tt+dt+ct+cd,a.model_dir,batch_size=128,thread_count=3)
  nt,nd,nc=len(tt),len(dt),len(ct);Xb=E[:nt];Db=E[nt:nt+nd];Xc=E[nt+nd:nt+nd+nc];Dc=E[nt+nd+nc:]
  fv=joblib.load(artifact/'F_vectorizers.joblib');Xf=normalize(hstack((fv['wv'].transform(tt),fv['cv'].transform(tt)),format='csr',dtype=np.float32),norm='l2',copy=False);Df=normalize(hstack((fv['wv'].transform(dt),fv['cv'].transform(dt)),format='csr',dtype=np.float32),norm='l2',copy=False)
  amap=joblib.load(artifact/'A.joblib');ap=[]
  for f in dv:ap.append(b.cue_predict(f['text'],amap['cue'],amap['direction']))
  calc={'A':{'fixed':ap}}
  for s in SEEDS:
   for name,X in [('F',Df),('B',Db)]:
    rr,dd=joblib.load(artifact/f'{name.lower()}_seed{s}.joblib');r=rr.predict(X);d=dd.predict(X).astype(bool);calc.setdefault(name,{})[str(s)]=[(str(x),bool(y)) for x,y in zip(r,d)]
   cc=joblib.load(artifact/f'c_seed{s}.joblib');calc.setdefault('C',{})[str(s)]=decode(cc,cc.decision_function(Dc))
 outcomes={}
 for i,row in enumerate(dev):
  if i>=len(saved):errors.append('missing_prediction_row');break
  rec=saved[i]
  if rec['cluster_id']!=row['cluster_id'] or rec['gold_answers']!=[q['answer']=='TRUE' for q in row['queries']]:errors.append(f'row_identity:{i}')
  for name,seedmap in calc.items():
   n=len(row['facts']);
   for skey,flat in seedmap.items():
    pp=flat[i*n:(i+1)*n];saved_sys=rec['systems'].get(name,{}).get(skey)
    if saved_sys is None:errors.append(f'missing_system:{name}:{skey}:{i}');continue
    expected=[{'relation':x,'source_first':y} for x,y in pp]
    if saved_sys['facts']!=expected:errors.append(f'fact_prediction:{name}:{skey}:{i}')
    got=answer_rows([row],[pp],rp,qp)['answers'];
    if saved_sys['answers']!=got:errors.append(f'answers:{name}:{skey}:{i}')
  oq=rec['systems']['O']['gold']['answers'];rule=b.parse_rule(row['rule']['text'],rp);qs=[b.parse_query(q['text'],qp) for q in row['queries']];og=b.execute([(f['relation'],f['source'],f['target']) for f in row['facts']],rule,qs)
  if oq!=og or og!=[q['answer']=='TRUE' for q in row['queries']]:errors.append(f'gold:{i}')
 if len(saved)!=len(dev):errors.append('prediction_row_count')
 summaries={}
 for name,seedmap in calc.items():
  summaries[name]={}
  for skey,flat in seedmap.items():summaries[name][skey]=answer_rows(dev,[flat[i*8:(i+1)*8] for i in range(len(dev))],rp,qp)
 summaries['O']={'gold':{'accuracy':1.0}}
 A=np.asarray([summaries['A']['fixed']['cluster_accuracy']]);mats={n:np.asarray([summaries[n][str(s)]['cluster_accuracy'] for s in SEEDS]) for n in ('F','B','C')};deltas={f'C_minus_{n}':boot(mats['C'],y) for n,y in [('A',A),('B',mats['B']),('F',mats['F'])]}
 cacc=float(np.mean([summaries['C'][str(s)]['accuracy'] for s in SEEDS]));cf1=float(np.mean([summaries['C'][str(s)]['edge_macro_f1_8way'] for s in SEEDS]));da=deltas['C_minus_A'];h1='PASS' if cacc>=.9 and cf1>=.85 and da['mean_delta']>=.03 and da['ci95_percentile'][0]>0 else ('FAIL' if cacc<.9 or cf1<.85 or da['mean_delta']<.03 or da['ci95_percentile'][1]<=0 else 'UNCERTAIN')
 metrics=json.loads((run/'metrics.json').read_text());
 if metrics['decisions']['H1']!=h1:errors.append('H1_decision')
 for n in ('C_minus_A','C_minus_B','C_minus_F'):
  if not np.allclose(deltas[n]['ci95_percentile'],metrics['paired_bootstrap'][n]['ci95_percentile'],atol=1e-12):errors.append(f'bootstrap:{n}')
 out={'status':'PASS' if not errors else 'FAIL','errors':len(errors),'first_errors':errors[:30],'rows_replayed':len(dev),'accuracy':{n:{k:v['accuracy'] for k,v in x.items()} for n,x in summaries.items()},'C_minus_A':deltas['C_minus_A'],'C_mean_edge_macro_f1_8way':cf1,'H1':h1,'train_sha256':sha(a.train),'development_sha256':sha(a.development),'development_rows':len(dev)}
 Path(a.report).parent.mkdir(parents=True,exist_ok=True);Path(a.report).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({k:out[k] for k in ('status','errors','rows_replayed','accuracy','C_minus_A','H1')},sort_keys=True))
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
