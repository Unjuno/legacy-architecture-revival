#!/usr/bin/env python3
"""Synthetic end-to-end triple-join comparison: phase-coded banks vs indexed tuples."""
from __future__ import annotations
import argparse, hashlib, itertools, json, os, platform, random, resource, subprocess, sys, time
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SEEDS=(19,31,43,59,73); SIZES=(4,8,16,32,64); STRATA=('sparse','dense')
ENTITIES=tuple(f'e{i}' for i in range(20)); AVAILABLE=ENTITIES[:18]
CONTROL=(('e0','e1'),('e1','e2'),('e2','e8'))
QUERIES=(('e0','e8'),('e18','e19'))+tuple((x,y) for x in ENTITIES for y in ENTITIES if (x,y) not in {('e0','e8'),('e18','e19')})[:98]

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def make_theory(seed,k,stratum):
 rng=random.Random(seed*100003+k*97+(0 if stratum=='sparse' else 1)); rows=[]
 if stratum=='sparse':
  A=tuple(f'e{i}' for i in range(1,10)); B=('e1',)+tuple(f'e{i}' for i in range(10,18))
  C=tuple(f'e{i}' for i in range(2,11)); D=('e2','e0')+tuple(f'e{i}' for i in range(11,18))
  pools=((AVAILABLE,A),(B,C),(D,AVAILABLE))
 else:
  pools=tuple((AVAILABLE,AVAILABLE) for _ in range(3))
 for idx,(lefts,rights) in enumerate(pools):
  anchor=CONTROL[idx]; candidates=[(x,y) for x in lefts for y in rights if (x,y)!=anchor]
  if stratum=='dense': candidates=[(x,y) for x in AVAILABLE for y in AVAILABLE if (x,y)!=anchor]
  selected=rng.sample(candidates,k-1); rows.append([list(anchor)]+[list(p) for p in selected])
  rng.shuffle(rows[-1])
 return {'seed':seed,'k':k,'stratum':stratum,'entities':list(ENTITIES),
         'relations':{'P0':rows[0],'P1':rows[1],'P2':rows[2]},'queries':[list(q) for q in QUERIES],
         'rule':{'antecedents':['P0(x0,x1)','P1(x1,x2)','P2(x2,x3)'],'consequent':'R(x0,x3)'}}

def capped_relations(kb,cap):
 rel={p:[tuple(r) for r in rows[:cap]] for p,rows in kb['relations'].items()}
 overflow={p:[list(r) for r in rows[cap:]] for p,rows in kb['relations'].items()}
 return rel,overflow

def indexed_join(kb,cap,marker):
 t0=time.perf_counter(); rel,overflow=capped_relations(kb,cap); entities=kb['entities']
 if marker:
  enc={e:i+1 for i,e in enumerate(entities)}; dec={v:k for k,v in enc.items()}
  rel={p:[(enc[a],enc[b]) for a,b in rs] for p,rs in rel.items()}
  queries=[(enc[a],enc[b]) for a,b in kb['queries']]
 else:
  enc=None; dec=None; queries=[tuple(q) for q in kb['queries']]
 indexes={p:defaultdict(list) for p in ('P0','P1','P2')}
 for p,tuples in rel.items():
  for a,b in tuples:indexes[p][a].append(b)
 build_s=time.perf_counter()-t0
 def batch():
  outputs=[]; probes=visited=extensions=proofs=0
  for source,target in queries:
   probes+=1; mid1s=indexes['P0'].get(source,[]); visited+=len(mid1s); count=0
   for mid1 in mid1s:
    extensions+=1; probes+=1; mid2s=indexes['P1'].get(mid1,[]); visited+=len(mid2s)
    for mid2 in mid2s:
     extensions+=1; probes+=1; ends=indexes['P2'].get(mid2,[]); visited+=len(ends)
     for end in ends:
      extensions+=1
      if end==target:count+=1
   proofs+=count; outputs.append({'query':[dec[source],dec[target]] if marker else [source,target],
                                 'answer':count>0,'proof_count':count})
  return outputs,{'index_probes':probes,'bucket_rows_visited':visited,'partial_extensions':extensions,'proofs':proofs}
 first_t=time.perf_counter(); first,counters=batch(); first_s=time.perf_counter()-first_t
 batch() # registered warm-up, not included in repeated samples
 timings=[]; latest=None
 for _ in range(5):
  t=time.perf_counter();latest,c=batch();timings.append(time.perf_counter()-t)
 if c!=counters or latest!=first:raise RuntimeError('nondeterministic query batch')
 return {'method':'marker_phase_bank' if marker else 'indexed_relational','cap':cap,'answers':first,
         'phase_map':enc,
         'overflow':overflow,'operation_counts':counters,'timings_seconds':timings,
         'median_query_batch_seconds':sorted(timings)[len(timings)//2],
         'load_build_query_seconds':build_s+first_s,'build_seconds':build_s,
         'serialized_input_bytes':None,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}

def worker(method,path,cap):
 t=time.perf_counter();kb=json.loads(path.read_text());load_s=time.perf_counter()-t
 result=indexed_join(kb,cap,method=='marker_phase_bank')
 result['load_seconds']=load_s;result['load_build_query_seconds']+=load_s
 result['serialized_input_bytes']=path.stat().st_size
 print(json.dumps(result,separators=(',',':')))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path);ap.add_argument('commit',nargs='?');ap.add_argument('--worker',nargs=3,metavar=('METHOD','INPUT','CAP'))
 a=ap.parse_args()
 if a.worker:
  method,path,cap=a.worker
  if method not in {'marker_phase_bank','indexed_relational'}:raise ValueError(method)
  worker(method,Path(path),int(cap));return
 if a.run is None or not a.commit:ap.error('main mode requires --run and frozen commit')
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
 if head!=a.commit or dirty:raise RuntimeError(f'clean frozen commit required: head={head} dirty={bool(dirty)}')
 if a.run.exists() and any(a.run.iterdir()):raise FileExistsError(a.run)
 a.run.mkdir(parents=True,exist_ok=True); inp=a.run/'inputs';inp.mkdir()
 cells=[]; theories=[];start=time.perf_counter()
 for seed,k,stratum in itertools.product(SEEDS,SIZES,STRATA):
  kb=make_theory(seed,k,stratum); cid=f's{seed}_k{k}_{stratum}';theories.append((cid,kb))
  (inp/f'{cid}.json').write_text(json.dumps(kb,separators=(',',':'))+'\n')
 for idx,(cid,kb) in enumerate(theories):
  cell={'cell_id':cid,'seed':kb['seed'],'k':kb['k'],'stratum':kb['stratum'],'query_count':len(kb['queries']),'methods':[]}
  order=('marker_phase_bank','indexed_relational') if idx%2==0 else ('indexed_relational','marker_phase_bank')
  for cap in (64,2,4):
   methods=[]
   for method in order:
    cmd=[sys.executable,str(Path(__file__).resolve()),'--worker',method,str(inp/f'{cid}.json'),str(cap)]
    out=subprocess.check_output(cmd,cwd=ROOT,text=True);methods.append(json.loads(out))
   cell['methods'].extend(methods)
  cells.append(cell)
 (a.run/'cells.jsonl').write_text(''.join(json.dumps(c,separators=(',',':'))+'\n' for c in cells))
 env={'commit':head,'runner':'experiments/shruti_cm5/end_to_end_query.py','python':platform.python_version(),
      'platform':platform.platform(),'cpu_model':next((l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name')),platform.processor()),
      'logical_cpus':os.cpu_count(),'backend':'isolated single-process Python workers; standard library; no accelerator','seed_values':list(SEEDS),
      'cell_count':len(cells),'query_cases':sum(c['query_count'] for c in cells),'elapsed_wall_seconds_descriptive':time.perf_counter()-start}
 (a.run/'environment.json').write_text(json.dumps(env,indent=2)+'\n')
 summary={'status':'EXECUTED_PENDING_INDEPENDENT_VERIFICATION','scope':'synthetic three-antecedent join path; not source-faithful SHRUTI k2, H1/H2/H3 or CM-5 performance','cells':len(cells),'queries_per_cell':len(QUERIES),'capacities':[64,2,4],
          'seed_values':list(SEEDS),'k_values':list(SIZES),'strata':list(STRATA),'whole-run_wall_seconds_descriptive':env['elapsed_wall_seconds_descriptive']}
 (a.run/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 files=sorted(p for p in a.run.rglob('*') if p.is_file() and p.name!='SHA256SUMS')
 (a.run/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.relative_to(a.run)}\n' for p in files))
 print(json.dumps(summary))
if __name__=='__main__':main()
