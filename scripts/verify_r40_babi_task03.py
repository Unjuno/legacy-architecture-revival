#!/usr/bin/env python3
"""Independent replay of R40 source parsing, event extraction, Q, and saved model outputs."""
from __future__ import annotations
import argparse,hashlib,json,pickle,re,sys,subprocess,importlib.metadata
from dataclasses import dataclass
from pathlib import Path
import tarfile
ROOT=Path(__file__).resolve().parents[1]
TRAIN=ROOT/'results/babi_task03_candidate_20261205_r1/source/qa3_train.txt'
ARCHIVE=ROOT/'data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz'
EVAL_MEMBER='tasks_1-20_v1-2/en-valid/qa3_valid.txt'
TRAIN_SHA='3177a5aa6de0b6a0f83a341f0929c5a0db85239cffa615dcf6fd36bd28e10258'
OUT=ROOT/'results/r40_babi_task03_h1_h2_h3_20261205_r1'
FREEZE=ROOT/'experiments/babi_task03_h1_h2_h3/freeze_manifest.json'
@dataclass(frozen=True)
class Event:
 kind:str;actor:str;item:str='';location:str='';line_id:int=-1
@dataclass(frozen=True)
class Query:
 item:str;destination:str;answer:str;line_id:int;question:str
@dataclass
class Story:
 story_id:int;facts:list;queries:list

def sha(b):return hashlib.sha256(b).hexdigest()
def package_list():return sorted(x for x in subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True).splitlines() if x.split('@',1)[0].strip().lower().replace('_','-')!='en-core-web-sm')
def installed_model_tree_hash():
 import spacy
 p=Path(spacy.util.get_package_path('en_core_web_sm'));h=hashlib.sha256()
 for f in sorted(x for x in p.rglob('*') if x.is_file()):h.update(f.relative_to(p).as_posix().encode());h.update(b'\0');h.update(f.read_bytes())
 return h.hexdigest()
def eval_bytes():
 with tarfile.open(ARCHIVE,'r:gz') as tf:
  m=tf.extractfile(EVAL_MEMBER)
  if m is None:raise SystemExit('official valid member missing')
  return m.read()
def entity(s):
 s=re.sub(r'\s+',' ',s.strip().rstrip('.,?!')).casefold()
 for a in ('the ','a ','an '):
  if s.startswith(a):return s[len(a):]
 return s
def scan(text):
 stories=[];current=None;sid=-1;errors=[]
 for no,line in enumerate(text.splitlines(),1):
  if not line.strip():continue
  m=re.fullmatch(r'(\d+) (.*)',line)
  if not m:errors.append(no);continue
  idx=int(m.group(1));body=m.group(2)
  if idx==1:
   if current is not None:stories.append(current)
   sid+=1;current=Story(sid,[],[])
  if current is None:errors.append(no);continue
  cols=body.split('\t')
  if len(cols)==1:current.facts.append((idx,cols[0].strip()))
  elif len(cols)==3:
   q=re.fullmatch(r'^Where was (?:(?:the|a|an) )?(.+?) before (?:(?:the|a|an) )?(.+?)\?$',cols[0].strip(),re.I)
   if not q:errors.append(no);continue
   current.queries.append(Query(entity(q.group(1)),entity(q.group(2)),entity(cols[1]),idx,cols[0].strip()))
  else:errors.append(no)
 if current is not None:stories.append(current)
 return stories,errors

def event_a(text,line):
 s=text.strip();patterns=[('pickup',r'^(.+?) (?:picked up|picked|grabbed|got|took) (?:(?:the|a|an) )?(.+?)\.$'),('move',r'^(.+?) (?:went|travelled|traveled|journeyed|moved) (?:back )?to (?:(?:the|a|an) )?(.+?)\.$'),('drop',r'^(.+?) (?:put down) (?:(?:the|a|an) )?(.+?)\.$'),('drop',r'^(.+?) (?:dropped|left|discarded) (?:(?:the|a|an) )?(.+?)\.$')]
 for kind,pat in patterns:
  m=re.fullmatch(pat,s,re.I)
  if not m:continue
  actor=entity(m.group(1));arg=m.group(2).strip();there=arg.casefold().endswith(' there')
  if there:arg=arg[:-6].rstrip()
  arg=entity(arg)
  if kind=='move':return Event(kind,actor,location=arg,line_id=line)
  return Event(kind,actor,item=arg,location='there' if there else '',line_id=line)
 return None

class IndependentSpacy:
 def __init__(self):
  import spacy
  self.nlp=spacy.load('en_core_web_sm',disable=['ner','senter'])
 def parse(self,text,line):
  doc=self.nlp(text);root=next((t for t in doc if t.dep_=='ROOT'),None)
  if root is None:return None
  sub=next((t for t in root.children if t.dep_ in {'nsubj','nsubjpass','csubj'}),None)
  if sub is None:return None
  actor=entity(' '.join(t.text for t in sub.subtree));children=list(root.children)
  obj=next((t for t in children if t.dep_ in {'dobj','obj','attr','oprd'}),None)
  def prep(lemma):
   for t in root.subtree:
    if t.dep_ in {'prep','agent','obl'} and t.lemma_.casefold()==lemma:
     return next((x for x in t.children if x.dep_ in {'pobj','obj'}),None)
   return None
  lemma=root.lemma_.casefold()
  if lemma in {'pick','grab','get','take'}:
   if obj is None:return None
   item=' '.join(t.text for t in obj.subtree);here=any(t.lemma_.casefold()=='there' for t in doc)
   item=entity(item.removesuffix(' there'));return Event('pickup',actor,item,'there' if here else '',line)
  if lemma in {'go','travel','journey','move'}:
   dest=prep('to')
   if dest is None:return None
   return Event('move',actor,location=entity(' '.join(t.text for t in dest.subtree)),line_id=line)
  if lemma in {'drop','leave','discard','put'}:
   if lemma=='put' and not any(t.lemma_.casefold()=='down' for t in doc):return None
   if obj is None:return None
   item=' '.join(t.text for t in obj.subtree);item=entity(item.removesuffix(' there'))
   here=any(t.lemma_.casefold()=='there' for t in doc)
   return Event('drop',actor,item,'there' if here else '',line)
  return None

def q_run(events,q):
 actorloc={};carried={};answer=None
 for e in sorted(events,key=lambda z:z.line_id):
  if e.kind=='pickup':
   carried[e.item]=e.actor
  elif e.kind=='move':
   old=actorloc.get(e.actor);new=old if e.location=='there' else e.location
   if new is None:continue
   for obj,holder in list(carried.items()):
    if holder==e.actor:
     if obj==q.item and new==q.destination and old is not None:answer=old
   actorloc[e.actor]=new
  elif e.kind=='drop':carried.pop(e.item,None)
 return answer

def qtext(st,q):return '\n'.join([t for n,t in st.facts if n<q.line_id]+[q.question])
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,default=OUT);ap.add_argument('--split',choices=['train','eval'],default='train');a=ap.parse_args()
 if not FREEZE.is_file():raise SystemExit('FROZEN AUDIT BLOCKED: freeze manifest absent; no split may be opened')
 frozen=json.loads(FREEZE.read_text())
 if frozen.get('test_accessed') is not False:raise SystemExit('FROZEN AUDIT BLOCKED: test must remain closed')
 needed={'runner':ROOT/'scripts/run_r40_babi_task03.py','verifier':Path(__file__),'core':ROOT/'experiments/babi_task03_h1_h2_h3/core.py','representations':ROOT/'experiments/babi_task03_h1_h2_h3/representations.py','models':ROOT/'experiments/babi_task03_h1_h2_h3/models.py','benchmark':ROOT/'scripts/benchmark_r40_babi_task03.py'}
 needed['analysis']=ROOT/'scripts/analyze_r40_babi_task03.py';needed['plan']=ROOT/'research/R40_BABI_TASK03_H1_H2_H3_PLAN.md';needed['dependency_lock']=ROOT/'experiments/babi_task03_h1_h2_h3/requirements-lock.txt';needed['freeze_script']=ROOT/'scripts/create_r40_freeze_manifest.py'
 needed['finalizer']=ROOT/'scripts/finalize_r40_archive.py'
 needed['fixture_smoke']=ROOT/'scripts/smoke_r40_implementations.py'
 for key,path in needed.items():
  if not path.is_file() or frozen.get('code_sha256',{}).get(key)!=sha(path.read_bytes()):raise SystemExit(f'FROZEN AUDIT BLOCKED: {key} hash absent/mismatch')
 if frozen.get('train_sha256')!=TRAIN_SHA or sha(TRAIN.read_bytes())!=TRAIN_SHA:raise SystemExit('FROZEN AUDIT BLOCKED: train hash mismatch')
 if frozen.get('source_archive_sha256')!=sha(ARCHIVE.read_bytes()) or frozen.get('model_wheel_sha256')!='1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85':raise SystemExit('FROZEN AUDIT BLOCKED: source/model identity mismatch')
 locked=sorted(x for x in (ROOT/'experiments/babi_task03_h1_h2_h3/requirements-lock.txt').read_text().splitlines() if x and not x.startswith('#'))
 if package_list()!=frozen.get('package_freeze') or package_list()!=locked:raise SystemExit('FROZEN AUDIT BLOCKED: environment package set mismatch')
 if importlib.metadata.version('spacy')!='3.8.0' or importlib.metadata.version('en-core-web-sm')!='3.8.0' or installed_model_tree_hash()!=frozen.get('model_tree_sha256'):raise SystemExit('FROZEN AUDIT BLOCKED: installed model artifact mismatch')
 evraw=eval_bytes() if a.split=='eval' else None
 if a.split=='eval' and (frozen.get('eval_member')!=EVAL_MEMBER or frozen.get('eval_sha256')!=sha(evraw)):raise SystemExit('FROZEN AUDIT BLOCKED: official evaluation hash mismatch')
 raw=TRAIN.read_bytes()
 if sha(raw)!=TRAIN_SHA:raise SystemExit('train hash mismatch')
 stories,errors=scan(raw.decode())
 target=stories if a.split=='train' else scan(evraw.decode())[0]
 if a.split=='eval':
  _,eval_errors=scan(evraw.decode())
  if eval_errors:raise SystemExit(f'evaluation source parse errors: {len(eval_errors)}')
 saved=[json.loads(x) for x in (a.run/'predictions.jsonl').read_text().splitlines()]
 if any(x['split']!=a.split for x in saved):raise SystemExit('saved split mismatch')
 profile=json.loads((a.run/'profile.json').read_text());seeds=profile['seeds']
 expected_labels={'A','B','D','O'}|{f'{m}_seed{s}' for s in seeds for m in ('C','E','F','G')}
 expected={(m,st.story_id,q.line_id) for m in expected_labels for st in target for q in st.queries}
 observed=[(x['method'],x['story_id'],x['line_id']) for x in saved]
 if len(observed)!=len(set(observed)):raise SystemExit('duplicate prediction IDs')
 missing=expected-set(observed);extra=set(observed)-expected
 sp=IndependentSpacy();model_cache={};seen=0;mismatches=[];unparsed=0
 for row in saved:
  st=target[row['story_id']];q=next((q for q in st.queries if q.line_id==row['line_id']),None)
  if q is None: mismatches.append({'row':row,'error':'query missing'});continue
  meth=row['method'];events=[]
  if meth in {'A','B','D'} or meth.startswith(('C_','E_')):
   for line,text in st.facts:
    if line>=q.line_id:continue
    if meth=='A':e=event_a(text,line)
    elif meth in {'B','D'}:e=sp.parse(text,line)
    else:
     if meth not in model_cache:model_cache[meth]=pickle.loads((a.run/(meth.replace('_','_')+'.pkl')).read_bytes())
     e=model_cache[meth].parse(text,line)
    if e is None:unparsed+=1
    else:events.append(e)
   pred=q_run(events,q)
  elif meth.startswith(('F_','G_')):
   if meth not in model_cache:model_cache[meth]=pickle.loads((a.run/(meth+'.pkl')).read_bytes())
   pred=model_cache[meth].predict(qtext(st,q))
  elif meth=='O':pred=q.answer
  else:mismatches.append({'row':row,'error':'unknown method'});continue
  seen+=1
  if pred!=row.get('predicted') or (pred==q.answer)!=row.get('correct') or row.get('gold')!=q.answer or row.get('question')!=q.question:
   mismatches.append({'split':a.split,'method':meth,'story_id':st.story_id,'line_id':q.line_id,'saved':row.get('predicted'),'replayed':pred,'gold':q.answer})
 target_rows=[json.loads(x) for x in (a.run/'distillation_targets.jsonl').read_text().splitlines()]
 target_mismatches=[];expected_target_keys={(st.story_id,q.line_id) for st in stories for q in st.queries}
 target_keys=[(x.get('story_id'),x.get('line_id')) for x in target_rows]
 target_coverage_error=(len(target_keys)!=len(set(target_keys)) or set(target_keys)!=expected_target_keys)
 for st in stories:
  for q in st.queries:
   evs=[];runtime_q=Query(q.item,q.destination,'',q.line_id,q.question)
   for line,text in st.facts:
    if line>=q.line_id:continue
    e=sp.parse(text,line)
    if e is not None:evs.append(e)
   pred=q_run(evs,runtime_q)
   match=next((x for x in target_rows if x['story_id']==st.story_id and x['line_id']==q.line_id),None)
   if match is None or match.get('predicted')!=pred or match.get('gold')!=q.answer:target_mismatches.append({'story_id':st.story_id,'line_id':q.line_id,'expected_teacher':pred,'saved':match})
 profile_results=profile['results'];metric_errors=[];by_method={}
 for r in saved:by_method.setdefault(r['method'],[]).append(r)
 for method,rr in by_method.items():
  vals=profile_results.get(method)
  if vals is None:metric_errors.append(f'{method}: profile row missing');continue
  n=len(rr);lat=sorted(int(x['latency_ns']) for x in rr);wall=sum(lat)
  acc=sum(bool(x['correct']) for x in rr)/n if n else None
  p50=lat[int((n-1)*.50)] if n else None;p95=lat[int((n-1)*.95)] if n else None
  checks={'n':n,'accuracy':acc,'mean_latency_ns':wall/n if n else None,'p50_latency_ns':p50,'p95_latency_ns':p95,'throughput_per_second':1e9*n/wall if wall else None}
  for k,v in checks.items():
   got=vals.get(k)
   if got is None or v is None:
    if got!=v:metric_errors.append(f'{method}.{k}: expected {v}, got {got}')
   elif abs(float(got)-float(v))>max(1e-9,abs(float(v))*1e-12):metric_errors.append(f'{method}.{k}: expected {v}, got {got}')
  if method in {'A','B','D'} or method.startswith(('C_','E_')):
   den=sum(1 for st in target for q in st.queries for line,_ in st.facts if line<q.line_id)
   num=sum(int(x.get('event_count',0)) for x in rr);coverage=num/den if den else None
   got=(vals.get('coverage') or {}).get('coverage')
   if got is None or coverage is None or abs(float(got)-coverage)>1e-12:metric_errors.append(f'{method}.coverage: expected {coverage}, got {got}')
  if not vals.get('process_peak_rss_bytes') or vals['process_peak_rss_bytes']<=0:metric_errors.append(f'{method}: missing isolated worker peak RSS')
  if method!='O' and (not vals.get('model_bytes') or vals['model_bytes']<=0):metric_errors.append(f'{method}: missing model/artifact bytes')
 report={'audit':'PASS' if not(errors or mismatches or missing or extra or metric_errors or target_mismatches or target_coverage_error) else 'FAIL','split':a.split,'train_sha256':sha(raw),'stories':len(target),'saved_rows':len(saved),'expected_rows':len(expected),'missing_rows':len(missing),'extra_rows':len(extra),'replayed_rows':seen,'mismatches':len(mismatches),'metric_recompute_errors':metric_errors,'distillation_target_mismatches':len(target_mismatches),'distillation_target_coverage_error':target_coverage_error,'distillation_target_examples':target_mismatches[:20],'unparsed_events_on_replay':unparsed,'mismatch_examples':mismatches[:30],'verifier_sha256':sha(Path(__file__).read_bytes()),'validation_or_test_accessed':a.split!='train'}
 (a.run/f'independent_audit_{a.split}.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
 if report['audit']!='PASS':raise SystemExit(2)
if __name__=='__main__':main()
