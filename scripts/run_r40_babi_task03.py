#!/usr/bin/env python3
"""Frozen R40 A–O experiment runner. It refuses all fitting/evaluation until a freeze manifest exists."""
from __future__ import annotations
import argparse, hashlib, json, pickle, sys, time, subprocess, os, resource, importlib.metadata
from collections import Counter
from pathlib import Path
import tarfile
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1';os.environ['NUMEXPR_NUM_THREADS']='1'
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.babi_task03_h1_h2_h3.core import Event, execute, lexical_event, parse_runtime_query, parse_stories
from experiments.babi_task03_h1_h2_h3.models import DirectAnswerMLP, query_input
from experiments.babi_task03_h1_h2_h3.representations import EventStudent, SpacyEventParser

TRAIN=ROOT/'results/babi_task03_candidate_20261205_r1/source/qa3_train.txt'
ARCHIVE=ROOT/'data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz'
EVAL_MEMBER='tasks_1-20_v1-2/en-valid/qa3_valid.txt'
TRAIN_SHA='3177a5aa6de0b6a0f83a341f0929c5a0db85239cffa615dcf6fd36bd28e10258'
FREEZE=ROOT/'experiments/babi_task03_h1_h2_h3/freeze_manifest.json'
OUT=ROOT/'results/r40_babi_task03_h1_h2_h3_20261205_r1'

def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def digest(path:Path)->str:return sha(path.read_bytes())
def package_list():return sorted(x for x in subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True).splitlines() if x.split('@',1)[0].strip().lower().replace('_','-')!='en-core-web-sm')
def installed_model_tree_hash():
 import spacy
 p=Path(spacy.util.get_package_path('en_core_web_sm'));h=hashlib.sha256()
 for f in sorted(x for x in p.rglob('*') if x.is_file()):h.update(f.relative_to(p).as_posix().encode());h.update(b'\0');h.update(f.read_bytes())
 return h.hexdigest()
def eval_bytes():
 with tarfile.open(ARCHIVE,'r:gz') as tf:
  member=tf.extractfile(EVAL_MEMBER)
  if member is None:raise SystemExit('official valid member missing')
  return member.read()
def event_dict(e):
 return None if e is None else {'kind':e.kind,'actor':e.actor,'item':e.item,'location':e.location,'line_id':e.line_id}
def tuples(stories, parser):
 result=[]
 for st in stories:
  rows=[]
  for line,text in st.facts:rows.append(parser(text,line))
  result.append(rows)
 return result

def check_freeze(args):
 if not FREEZE.is_file():raise SystemExit('FROZEN RUN BLOCKED: freeze_manifest.json absent; do not fit models or read evaluation splits')
 m=json.loads(FREEZE.read_text())
 if m.get('test_accessed') is not False:raise SystemExit('FROZEN RUN BLOCKED: freeze manifest does not declare test closed')
 required={'runner':Path(__file__),'core':ROOT/'experiments/babi_task03_h1_h2_h3/core.py','representations':ROOT/'experiments/babi_task03_h1_h2_h3/representations.py','models':ROOT/'experiments/babi_task03_h1_h2_h3/models.py','verifier':ROOT/'scripts/verify_r40_babi_task03.py','benchmark':ROOT/'scripts/benchmark_r40_babi_task03.py'}
 required['analysis']=ROOT/'scripts/analyze_r40_babi_task03.py';required['plan']=ROOT/'research/R40_BABI_TASK03_H1_H2_H3_PLAN.md';required['dependency_lock']=ROOT/'experiments/babi_task03_h1_h2_h3/requirements-lock.txt';required['freeze_script']=ROOT/'scripts/create_r40_freeze_manifest.py'
 required['finalizer']=ROOT/'scripts/finalize_r40_archive.py'
 required['fixture_smoke']=ROOT/'scripts/smoke_r40_implementations.py'
 for name,p in required.items():
  if not p.is_file() or m.get('code_sha256',{}).get(name)!=digest(p):raise SystemExit(f'FROZEN RUN BLOCKED: {name} hash absent/mismatch')
 if m.get('model_wheel_sha256')!='1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85':raise SystemExit('FROZEN RUN BLOCKED: spaCy model wheel digest mismatch')
 if package_list()!=m.get('package_freeze') or package_list()!=sorted(x for x in (ROOT/'experiments/babi_task03_h1_h2_h3/requirements-lock.txt').read_text().splitlines() if x and not x.startswith('#')):raise SystemExit('FROZEN RUN BLOCKED: active Python package set differs from frozen lock')
 if importlib.metadata.version('spacy')!='3.8.0' or importlib.metadata.version('en-core-web-sm')!='3.8.0' or installed_model_tree_hash()!=m.get('model_tree_sha256'):raise SystemExit('FROZEN RUN BLOCKED: installed spaCy/model artifact mismatch')
 if m.get('source_archive_sha256')!=digest(ARCHIVE):raise SystemExit('FROZEN RUN BLOCKED: source archive identity mismatch')
 if m.get('train_sha256')!=TRAIN_SHA or digest(TRAIN)!=TRAIN_SHA:raise SystemExit('FROZEN RUN BLOCKED: train identity mismatch')
 if [int(x) for x in args.seeds.split(',')]!=m.get('seeds'):raise SystemExit('FROZEN RUN BLOCKED: seed list mismatch')
 if args.split!='train':
  vb=eval_bytes()
  if m.get('eval_member')!=EVAL_MEMBER or m.get('eval_sha256')!=sha(vb):raise SystemExit('FROZEN RUN BLOCKED: official evaluation digest mismatch')
 return m

def load(path:Path):
 stories,errors=parse_stories(path.read_text(encoding='utf-8'))
 if errors:raise SystemExit(f'source parse errors: {len(errors)}')
 return stories

def load_text(raw:bytes):
 stories,errors=parse_stories(raw.decode('utf-8'))
 if errors:raise SystemExit(f'source parse errors: {len(errors)}')
 return stories

def teacher_rows(stories, parser):
 out=[]
 for st in stories:
  for q in st.queries:
   runtime_q=parse_runtime_query(q.question,q.line_id)
   events=[]
   for line,text in st.facts:
    if line>=q.line_id:continue
    e=parser(text,line)
    if e is not None:events.append(e)
   out.append((st,q,execute(events,runtime_q) if runtime_q is not None else None))
 return out

def train_models(train_stories, seeds):
 start=time.perf_counter()
 facts=[(text,parser(text,line)) for st in train_stories for line,text in st.facts for parser in (lexical_event,)]
 a_feature_seconds=time.perf_counter()-start
 a_sent=[x[0] for x in facts];a_events=[x[1] for x in facts]
 start=time.perf_counter()
 bp=SpacyEventParser()
 b_facts=[(text,bp.parse(text,line)) for st in train_stories for line,text in st.facts]
 b_feature_seconds=time.perf_counter()-start
 b_sent=[x[0] for x in b_facts];b_events=[x[1] for x in b_facts]
 # Train-query direct inputs use only raw pre-query facts and question text.
 start=time.perf_counter();f_inputs=[];f_labels=[];g_labels=[];d_train=[]
 for st in train_stories:
  for q in st.queries:
   f_inputs.append(query_input(st.facts,q.question,q.line_id));f_labels.append(q.answer)
 direct_input_seconds=time.perf_counter()-start
 start=time.perf_counter()
 for st,q,pred in teacher_rows(train_stories,bp.parse):
  g_labels.append(pred if pred is not None else '__ABSTAIN__');d_train.append({'story_id':st.story_id,'line_id':q.line_id,'predicted':pred,'gold':q.answer})
 teacher_inference_seconds=time.perf_counter()-start
 if len(f_inputs)!=len(g_labels):raise SystemExit('direct target alignment error')
 learned={}
 for seed in seeds:
  start=time.perf_counter();c=EventStudent(seed).fit(b_sent,b_events);csec=time.perf_counter()-start
  start=time.perf_counter();e=EventStudent(seed).fit(a_sent,a_events);esec=time.perf_counter()-start
  start=time.perf_counter();f=DirectAnswerMLP(seed).fit(f_inputs,f_labels);fsec=time.perf_counter()-start
  start=time.perf_counter();g=DirectAnswerMLP(seed).fit(f_inputs,g_labels);gsec=time.perf_counter()-start
  learned[seed]={'C':c,'E':e,'F':f,'G':g,'fit_seconds':{'C':csec,'E':esec,'F':fsec,'G':gsec},'fit_diagnostics':{'C':c.fit_diagnostics,'E':e.fit_diagnostics,'F':f.fit_diagnostics,'G':g.fit_diagnostics}}
 offline={'A_lexical_feature_generation_seconds':a_feature_seconds,'B_spacy_load_plus_feature_generation_seconds':b_feature_seconds,'direct_input_generation_seconds':direct_input_seconds,'D_train_teacher_inference_seconds':teacher_inference_seconds,'fit_seconds_by_seed':{str(seed):models['fit_seconds'] for seed,models in learned.items()},'fit_diagnostics_by_seed':{str(seed):models['fit_diagnostics'] for seed,models in learned.items()}}
 return bp,learned,d_train,offline

def eval_symbolic(stories, parser, method):
 rows=[]; total=0;parsed=0
 for st in stories:
  for q in st.queries:
   start=time.perf_counter_ns();events=[]
   runtime_q=parse_runtime_query(q.question,q.line_id)
   if runtime_q is not None:
    for line,text in st.facts:
     if line>=runtime_q.line_id:continue
     ev=parser(text,line)
     if ev is not None:events.append(ev);parsed+=1
     total+=1
    pred=execute(events,runtime_q)
   else:pred=None
   elapsed=time.perf_counter_ns()-start
   rows.append({'method':method,'story_id':st.story_id,'line_id':q.line_id,'question':q.question,'gold':q.answer,'predicted':pred,'correct':pred==q.answer,'latency_ns':elapsed,'event_count':len(events),'support_ids_diagnostic':list(q.support_ids)})
 return rows,{'event_sentences_seen':total,'events_extracted':parsed,'coverage':parsed/total if total else None}

def eval_direct(stories, model, method):
 rows=[]
 for st in stories:
  for q in st.queries:
   start=time.perf_counter_ns();text=query_input(st.facts,q.question,q.line_id);pred=model.predict(text);elapsed=time.perf_counter_ns()-start
   rows.append({'method':method,'story_id':st.story_id,'line_id':q.line_id,'question':q.question,'gold':q.answer,'predicted':pred,'correct':pred==q.answer,'latency_ns':elapsed,'support_ids_diagnostic':list(q.support_ids)})
 return rows

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--split',choices=['train','eval'],default='train');ap.add_argument('--eval-path',type=Path);ap.add_argument('--seeds',default='4101,4102,4103');ap.add_argument('--output',type=Path,default=OUT);ap.add_argument('--worker-method');ap.add_argument('--worker-seed',type=int);ap.add_argument('--worker-output',type=Path);a=ap.parse_args()
 freeze=check_freeze(a)  # Fail closed before opening the training or evaluation payload.
 if a.worker_method:
  worker(a,freeze);return
 if a.output.exists() and any(a.output.iterdir()):raise SystemExit(f'output archive already exists; preserve it and choose a new run path: {a.output}')
 raw=TRAIN.read_bytes()
 train=load(TRAIN)
 seeds=[int(x) for x in a.seeds.split(',')]
 bp,learned,d_train,offline=train_models(train,seeds)
 methods={};a.output.mkdir(parents=True,exist_ok=True)
 (a.output/'distillation_targets.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in d_train))
 for seed,models in learned.items():
  for name in ('C','E','F','G'):(a.output/f'{name}_seed{seed}.pkl').write_bytes(pickle.dumps(models[name],protocol=pickle.HIGHEST_PROTOCOL))
 labels=['A','B','D','O']+[f'{x}_seed{s}' for s in seeds for x in ('C','E','F','G')]
 for label in labels:
  method=label.split('_')[0];seed=int(label.split('_seed')[1]) if '_seed' in label else None
  worker_path=a.output/f'.worker_{label}.json'
  cmd=[sys.executable,str(Path(__file__).resolve()),'--split',a.split,'--output',str(a.output),'--worker-method',method,'--worker-output',str(worker_path)]
  if seed is not None:cmd+=['--worker-seed',str(seed)]
  start=time.perf_counter();subprocess.run(cmd,check=True,env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1'});wall=time.perf_counter()-start
  rec=json.loads(worker_path.read_text());worker_path.unlink();rec['worker_wall_seconds']=wall
  methods[label]=rec
 for seed,models in learned.items():
  for name in ('C','E','F','G'):
   methods[f'{name}_seed{seed}']['fit_seconds']=models['fit_seconds'][name]
   methods[f'{name}_seed{seed}']['model_bytes']=(a.output/f'{name}_seed{seed}.pkl').stat().st_size
 import spacy
 model_dir=Path(spacy.util.get_package_path('en_core_web_sm'));model_bytes=sum(x.stat().st_size for x in model_dir.rglob('*') if x.is_file())
 methods['A']['model_bytes']=Path(__file__).stat().st_size+Path(ROOT/'experiments/babi_task03_h1_h2_h3/core.py').stat().st_size
 methods['B']['model_bytes']=methods['D']['model_bytes']=model_bytes
 with (a.output/'predictions.jsonl').open('w') as f:
  for name,rec in methods.items():
   for row in rec['predictions']:f.write(json.dumps({'split':a.split,**row},ensure_ascii=False)+'\n')
 target_count=len(methods['O']['predictions']);target_story_count=len(set(r['story_id'] for r in methods['O']['predictions']))
 summary={}
 for name,rec in methods.items():
  rows=rec['predictions'];lat=sorted(x['latency_ns'] for x in rows)
  pct=lambda p:lat[min(len(lat)-1,int((len(lat)-1)*p))] if lat else None
  wall_ns=sum(lat)
  summary[name]={'n':len(rows),'accuracy':sum(x['correct'] for x in rows)/len(rows) if rows else None,'mean_latency_ns':(wall_ns/len(rows)) if rows else None,'p50_latency_ns':pct(.50),'p95_latency_ns':pct(.95),'throughput_per_second':(1e9*len(rows)/wall_ns) if wall_ns else None,'coverage':rec.get('coverage'),'fit_seconds':rec.get('fit_seconds'),'model_bytes':rec.get('model_bytes'),'process_peak_rss_bytes':rec.get('process_peak_rss_bytes'),'worker_init_seconds':rec.get('init_seconds'),'worker_wall_seconds':rec.get('worker_wall_seconds'),'runtime_modules':rec.get('runtime_modules')}
 profile={'status':'SCREEN_COMPLETE','split':a.split,'train_sha256':sha(raw),'eval_member':EVAL_MEMBER if a.split=='eval' else None,'eval_sha256':freeze.get('eval_sha256') if a.split=='eval' else None,'stories':target_story_count,'questions':target_count,'seeds':seeds,'offline_costs':offline,'results':summary,'source_parse_scope':'query-time facts only; support ids are output diagnostics and are never model inputs','resource_limitations':'paired story-bootstrap intervals and energy are computed/not measured by separate frozen analysis; startup is reported apart from steady-state per-query latency'}
 (a.output/'profile.json').write_text(json.dumps(profile,indent=2,ensure_ascii=False)+'\n');print(json.dumps(profile,indent=2,ensure_ascii=False))

def worker(args,freeze):
 stories=load(TRAIN) if args.split=='train' else load_text(eval_bytes())
 method=args.worker_method;label=method if args.worker_seed is None else f'{method}_seed{args.worker_seed}'
 start=time.perf_counter();parser=None;model=None
 if method in {'B','D'}:parser=SpacyEventParser().parse
 elif method in {'A'}:parser=lexical_event
 elif method in {'C','E','F','G'}:model=pickle.loads((args.output/f'{label}.pkl').read_bytes())
 init_seconds=time.perf_counter()-start
 cov=None
 if method in {'A','B','C','D','E'}:
  fn=parser if method in {'A','B','D'} else model.parse
  rows,cov=eval_symbolic(stories,fn,label)
 elif method in {'F','G'}:rows=eval_direct(stories,model,label)
 elif method=='O':rows=[{'method':'O','story_id':st.story_id,'line_id':q.line_id,'question':q.question,'gold':q.answer,'predicted':q.answer,'correct':True,'latency_ns':0,'support_ids_diagnostic':list(q.support_ids)} for st in stories for q in st.queries]
 else:raise SystemExit(f'unsupported method: {method}')
 peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024
 modules={'spacy':'spacy' in sys.modules,'torch':'torch' in sys.modules,'transformers':'transformers' in sys.modules}
 args.worker_output.write_text(json.dumps({'predictions':rows,'coverage':cov,'init_seconds':init_seconds,'process_peak_rss_bytes':peak,'runtime_modules':modules,'role':'diagnostic only' if method=='O' else None},ensure_ascii=False)+'\n')
if __name__=='__main__':main()
