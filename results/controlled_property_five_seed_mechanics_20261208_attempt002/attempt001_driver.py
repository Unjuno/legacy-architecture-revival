import json, pathlib, subprocess, sys, hashlib, time, resource, platform
ROOT=pathlib.Path('/workspace/legacy-architecture-revival')
sys.path.insert(0,str(ROOT))
from scripts.generate_controlled_property_inheritance import build_world
out=pathlib.Path('/tmp/cp_five_seed_bundle_20261208')
if out.exists(): raise SystemExit(f'refuse existing output: {out}')
out.mkdir(); (out/'routes').mkdir(); (out/'logs').mkdir()
seeds=[11,23,37,53,71]
def write(path,rows):
  with path.open('x') as f:
    for row in rows: f.write(json.dumps(row,sort_keys=True,separators=(',',':'))+'\n')
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
fit=[build_world(s,'train',n,0) for s in seeds for n in (16,64)]
eval=[build_world(s,'development',16,i) for s in seeds for i in range(100)] + [build_world(s,'development',64,0) for s in seeds]
fitp=out/'fit_worlds.jsonl'; evalp=out/'worlds.jsonl'; write(fitp,fit); write(evalp,eval)
cmds=[
 ('h1',[sys.executable,'scripts/run_controlled_property_h1.py','--fit-worlds',str(fitp),'--worlds',str(evalp),'--output-dir',str(out/'routes/h1'),'--mode','mechanics-only']),
 ('h2',[sys.executable,'scripts/run_controlled_property_h2.py','--worlds',str(evalp),'--output-dir',str(out/'routes/h2'),'--mode','mechanics-only']),
 ('h3',[sys.executable,'scripts/run_controlled_property_h3.py','--fit-worlds',str(fitp),'--worlds',str(evalp),'--output-dir',str(out/'routes/h3'),'--mode','mechanics-only']),
 ('o',[sys.executable,'scripts/run_controlled_property_o.py','--worlds',str(evalp),'--output-dir',str(out/'routes/o'),'--mode','mechanics-only'])]
start=time.monotonic(); children0=resource.getrusage(resource.RUSAGE_CHILDREN); summaries={}
for name,cmd in cmds:
  t=time.monotonic(); p=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
  (out/'logs'/f'{name}.json').write_text(json.dumps({'cmd':cmd,'rc':p.returncode,'elapsed_s':time.monotonic()-t,'stdout':p.stdout,'stderr':p.stderr},indent=2,sort_keys=True)+'\n')
  if p.returncode: raise SystemExit(f'{name} failed rc={p.returncode}: {p.stderr[-1600:]}')
rows={k:[] for k in ('predictions','extractions','timing_records')}
for name,_ in cmds:
  d=out/'routes'/name
  for fname,k in [('predictions.jsonl','predictions'),('extractions.jsonl','extractions'),('timing_records.jsonl','timing_records')]:
    with (d/fname).open() as f: rows[k].extend(json.loads(line) for line in f)
for k,items in rows.items(): write(out/f'{k}.jsonl',items)
groups=','.join(f'{s}:development' for s in seeds)
replays=[('prediction_replay',['scripts/verify_controlled_property_predictions.py','--worlds',str(evalp),'--predictions',str(out/'predictions.jsonl'),'--report',str(out/'prediction_replay.json'),'--expected-routes','A,B,C,D,E,G,O','--expected-h2-groups',groups]),('extraction_replay',['scripts/verify_controlled_property_extractions.py','--worlds',str(evalp),'--extractions',str(out/'extractions.jsonl'),'--report',str(out/'extraction_replay.json'),'--expected-routes','A,B,C,D,E,G,O','--expected-h2-groups',groups]),('timing_replay',['scripts/verify_controlled_property_timings.py','--worlds',str(evalp),'--predictions',str(out/'predictions.jsonl'),'--timing-records',str(out/'timing_records.jsonl'),'--report',str(out/'timing_replay.json')])]
for name,args in replays:
  p=subprocess.run([sys.executable,*args],cwd=ROOT,capture_output=True,text=True)
  (out/'logs'/f'{name}.json').write_text(json.dumps({'rc':p.returncode,'stdout':p.stdout,'stderr':p.stderr},indent=2,sort_keys=True)+'\n')
  if p.returncode: raise SystemExit(f'{name} failed: {p.stderr[-1600:]}')
routes={name:json.loads((out/'routes'/name/'runner_report.json').read_text()) for name,_ in cmds}
replay={name:json.loads((out/f'{name}.json').read_text()) for name,_ in replays}
children1=resource.getrusage(resource.RUSAGE_CHILDREN)
summary={'status':'PASS_MECHANICS_ONLY' if all(x.get('status')=='PASS' for x in replay.values()) else 'FAIL_MECHANICS','registered_result':False,'seeds':seeds,'fit_world_count':len(fit),'evaluation_world_count':len(eval),'evaluation_worlds_by_seed':{str(s):101 for s in seeds},'route_inventory':['A','B','C','D','E','G','O'],'route_statuses':{k:v.get('status') for k,v in routes.items()},'replay_statuses':{k:v.get('status') for k,v in replay.items()},'prediction_count':len(rows['predictions']),'extraction_record_count':len(rows['extractions']),'timing_record_count':len(rows['timing_records']),'elapsed_wall_s':time.monotonic()-start,'child_cpu_s':(children1.ru_utime+children1.ru_stime)-(children0.ru_utime+children0.ru_stime),'max_child_rss_kib':int(children1.ru_maxrss),'inputs_sha256':{'fit_worlds':sha(fitp),'worlds':sha(evalp)},'outputs_sha256':{k:sha(out/f'{k}.jsonl') for k in rows},'limitation':'synthetic mechanics only; no production orchestrator, registered inventory, task quality decision, or architecture efficiency claim'}
(out/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print(json.dumps(summary,sort_keys=True))
