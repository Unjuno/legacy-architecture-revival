#!/usr/bin/env python3
"""Confirmatory scale-up of the SHRUTI-inspired indexed triple-query screen."""
from __future__ import annotations
import argparse, hashlib, itertools, json, os, platform, random, resource, subprocess, sys, time
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SEEDS=(107,211,307,401,503); SIZES=(16,64,256,1024); STRATA=('sparse','dense')
ENTITIES=tuple(f'e{i}' for i in range(128)); AVAILABLE=ENTITIES[:126]
CONTROL=(('e0','e1'),('e1','e2'),('e2','e8'))
QUERIES=(('e0','e8'),('e126','e127'))+tuple((x,y) for x in ENTITIES for y in ENTITIES if (x,y) not in {('e0','e8'),('e126','e127')})[:498]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def make_theory(seed,k,stratum):
 rng=random.Random(seed*100003+k*97+(0 if stratum=='sparse' else 1))
 if stratum=='sparse':
  A=tuple(f'e{i}' for i in range(1,33));B=('e1',)+tuple(f'e{i}' for i in range(33,64))
  C=('e2',)+tuple(f'e{i}' for i in range(64,95));D=('e2',)+tuple(f'e{i}' for i in range(95,126))
  pools=((AVAILABLE,A),(B,C),(D,AVAILABLE))
 else:pools=tuple((AVAILABLE,AVAILABLE) for _ in range(3))
 tables=[]
 for idx,(lefts,rights) in enumerate(pools):
  anchor=CONTROL[idx];candidates=[(x,y) for x in lefts for y in rights if (x,y)!=anchor]
  if stratum=='dense':candidates=[(x,y) for x in AVAILABLE for y in AVAILABLE if (x,y)!=anchor]
  if len(candidates)<k-1:raise RuntimeError(f'NOT_RUN capacity assertion failed seed={seed} k={k} stratum={stratum} relation=P{idx}')
  rows=[anchor]+rng.sample(candidates,k-1);rng.shuffle(rows);tables.append([list(p) for p in rows])
 return {'seed':seed,'k':k,'stratum':stratum,'entities':list(ENTITIES),
         'relations':{'P0':tables[0],'P1':tables[1],'P2':tables[2]},
         'queries':[list(q) for q in QUERIES],
         'rule':{'antecedents':['P0(x0,x1)','P1(x1,x2)','P2(x2,x3)'],'consequent':'R(x0,x3)'}}

def execute(path,method):
 t=time.perf_counter();data=json.loads(path.read_text());load_s=time.perf_counter()-t
 cap=1024;rel={p:[tuple(r[:]) for r in rows[:cap]] for p,rows in data['relations'].items()}
 phase={e:i+1 for i,e in enumerate(data['entities'])} if method=='phase_coded' else None
 if phase:
  rel={p:[(phase[a],phase[b]) for a,b in rows] for p,rows in rel.items()}
  queries=[(phase[a],phase[b]) for a,b in data['queries']]
 else:queries=[tuple(q) for q in data['queries']]
 indexes={p:defaultdict(list) for p in ('P0','P1','P2')}
 for pred,rows in rel.items():
  for left,right in rows:indexes[pred][left].append(right)
 build_s=time.perf_counter()-t-load_s
 decoder={v:k for k,v in phase.items()} if phase else None
 def batch():
  outputs=[];probes=visited=extensions=proofs=0
  for source,target in queries:
   probes+=1;middles=indexes['P0'].get(source,[]);visited+=len(middles);count=0
   for mid1 in middles:
    extensions+=1;probes+=1;second=indexes['P1'].get(mid1,[]);visited+=len(second)
    for mid2 in second:
     extensions+=1;probes+=1;ends=indexes['P2'].get(mid2,[]);visited+=len(ends)
     for end in ends:
      extensions+=1
      if end==target:count+=1
   proofs+=count
   q=(decoder[source],decoder[target]) if decoder else (source,target)
   outputs.append({'query':list(q),'answer':count>0,'proof_count':count})
  return outputs,{'index_probes':probes,'bucket_rows_visited':visited,'partial_extensions':extensions,'proofs':proofs}
 cold_t=time.perf_counter();answers,counts=batch();cold_query_s=time.perf_counter()-cold_t
 batch() # one warm-up excluded from timed repeats
 times=[];latest=None
 for _ in range(5):
  started=time.perf_counter();latest,current=batch();times.append(time.perf_counter()-started)
 if latest!=answers or current!=counts:raise RuntimeError('nondeterministic query output')
 return {'method':method,'cap':cap,'phase_map':phase,'answers':answers,'operation_counts':counts,
         'timings_seconds':times,'median_query_batch_seconds':sorted(times)[2],
         'load_seconds':load_s,'build_seconds':build_s,'first_query_batch_seconds':cold_query_s,
         'complete_path_seconds':load_s+build_s+cold_query_s,'serialized_input_bytes':path.stat().st_size,
         'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path);ap.add_argument('commit',nargs='?');ap.add_argument('--worker',nargs=2,metavar=('METHOD','INPUT'));a=ap.parse_args()
 if a.worker:
  method,path=a.worker
  if method not in {'phase_coded','indexed_tuple'}:raise ValueError(method)
  input_path=Path(path);result=execute(input_path,method);print(json.dumps(result,separators=(',',':')));return
 if a.run is None or not a.commit:ap.error('main mode requires --run and frozen commit')
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
 if head!=a.commit or dirty:raise RuntimeError(f'clean frozen commit required; head={head}; dirty={bool(dirty)}')
 if a.run.exists() and any(a.run.iterdir()):raise FileExistsError(a.run)
 a.run.mkdir(parents=True,exist_ok=True);input_dir=a.run/'inputs';input_dir.mkdir()
 theories=[]
 for seed,k,stratum in itertools.product(SEEDS,SIZES,STRATA):
  kb=make_theory(seed,k,stratum);cell_id=f's{seed}_k{k}_{stratum}';p=input_dir/f'{cell_id}.json'
  p.write_text(json.dumps(kb,separators=(',',':'))+'\n');theories.append((cell_id,kb,p))
 cells=[];started=time.perf_counter()
 for idx,(cell_id,kb,p) in enumerate(theories):
  order=('phase_coded','indexed_tuple') if idx%2==0 else ('indexed_tuple','phase_coded');methods=[]
  for method in order:
   command=[sys.executable,str(Path(__file__).resolve()),'--worker',method,str(p)]
   methods.append(json.loads(subprocess.check_output(command,cwd=ROOT,text=True)))
  cells.append({'cell_id':cell_id,'seed':kb['seed'],'k':kb['k'],'stratum':kb['stratum'],'methods':methods})
 (a.run/'cells.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in cells))
 elapsed=time.perf_counter()-started
 environment={'commit':head,'runner':'experiments/shruti_cm5/query_confirmation.py','python':platform.python_version(),
  'platform':platform.platform(),'cpu_model':next((l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),platform.processor()),
  'logical_cpus':os.cpu_count(),'backend':'isolated Python 3 standard-library workers; no accelerator','seed_values':list(SEEDS),
  'cells':len(cells),'queries':len(cells)*len(QUERIES),'whole_run_wall_seconds_descriptive':elapsed,'worker_startup_included_in_latency':False}
 summary={'status':'EXECUTED_PENDING_INDEPENDENT_VERIFICATION','scope':'synthetic three-antecedent join screen; marker-inspired IDs only; no broad architecture/H1/H2/H3 claim',
  'cells':len(cells),'queries_per_cell':len(QUERIES),'total_queries':len(cells)*len(QUERIES),'k_values':list(SIZES),'strata':list(STRATA),'full_capacity':1024,
  'primary_metric':'complete_path_seconds phase_coded/indexed_tuple','bootstrap_seed_clusters':len(SEEDS),'whole_run_wall_seconds_descriptive':elapsed}
 (a.run/'environment.json').write_text(json.dumps(environment,indent=2)+'\n');(a.run/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 files=sorted(x for x in a.run.rglob('*') if x.is_file() and x.name!='SHA256SUMS')
 (a.run/'SHA256SUMS').write_text(''.join(f'{sha(x)}  {x.relative_to(a.run)}\n' for x in files))
 print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
