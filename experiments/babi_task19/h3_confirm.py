#!/usr/bin/env python3
"""Locked isolated-process test confirmation for Task 19 marker/BFS/R-GCN."""
from __future__ import annotations
import argparse, hashlib, json, os, platform, random, resource, subprocess, sys, tarfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from experiments.babi_task19.feasibility import ARCHIVE,EXPECTED_ARCHIVE_SHA256,parse_split,read_member

TEST_MEMBER="tasks_1-20_v1-2/en-valid-10k/qa19_test.txt"
CHECKPOINT=ROOT/"results/babi_task19_rgcn_adequacy_20261204_r3/rgcn_seed11.pt"
CHECKPOINT_SHA256="ca0e7cca6172c612b86fd6c0b2df0f7750391c8bd8dd85875cb84522d709d9aa"
LABELS=ROOT/"results/babi_task19_rgcn_adequacy_20261204_r3/labels.json"
LABELS_SHA256="a42a754dbb0fd3dc23ab8b3bf5fcd7beebcdf62ff9d805d64228c2fa7d1c593d"
REPEATS=7

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def cpu_name():
    try:
        for line in Path('/proc/cpuinfo').read_text().splitlines():
            if line.lower().startswith('model name'): return line.split(':',1)[1].strip()
    except OSError: pass
    return platform.processor() or 'unknown'
def governor():
    try: return Path('/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor').read_text().strip()
    except OSError: return 'UNAVAILABLE'
def current_khz():
    try: return int(Path('/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq').read_text().strip())
    except (OSError,ValueError): return None

def graph_tensor(ex,torch):
    from experiments.babi_task19.feasibility import build_graph
    dirs=('north','south','east','west'); names=sorted({v for s,_,o in ex['facts'] for v in (s,o)}|{ex['source'],ex['target']}); ids={v:i for i,v in enumerate(names)}
    x=torch.zeros((1,6,2)); x[0,ids[ex['source']],0]=1.; x[0,ids[ex['target']],1]=1.
    a=torch.zeros((1,4,6,6)); g=build_graph(ex['facts'])
    for src,edges in g.items():
        for d,dst in edges: a[0,dirs.index(d),ids[dst],ids[src]]=1.
    return x,a,ids[ex['target']]

def graph_tensor_from_graph(g,ex,torch):
    dirs=('north','south','east','west'); names=sorted(set(g)|{v for edges in g.values() for _,v in edges}|{ex['source'],ex['target']}); ids={v:i for i,v in enumerate(names)}
    x=torch.zeros((1,6,2)); x[0,ids[ex['source']],0]=1.; x[0,ids[ex['target']],1]=1.
    a=torch.zeros((1,4,6,6))
    for src,edges in g.items():
        for d,dst in edges: a[0,dirs.index(d),ids[dst],ids[src]]=1.
    return x,a,ids[ex['target']]

def worker(method: str, out: Path):
    if out.exists() and any(out.iterdir()): raise FileExistsError(out)
    out.mkdir(parents=True,exist_ok=True)
    os.environ['OMP_NUM_THREADS']='1'; os.environ['MKL_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='1'
    if sha(ARCHIVE)!=EXPECTED_ARCHIVE_SHA256: raise ValueError('pinned source archive mismatch')
    started=time.perf_counter()
    with tarfile.open(ARCHIVE,'r:gz') as tf: raw=read_member(tf,TEST_MEMBER)
    examples,meta=parse_split(raw,'test')
    parser_s=float(meta['input_parse_seconds']); startup_parse_s=time.perf_counter()-started; route_times=[]; pass_predictions=[]; component_times=[]; torch_import_s=0.
    from experiments.babi_task19.feasibility import build_graph
    graph_t0=time.perf_counter(); graphs=[build_graph(ex['facts']) for ex in examples]; graph_build_s=time.perf_counter()-graph_t0
    if method=='rgcn':
        import_start=time.perf_counter()
        import torch
        from experiments.babi_task19.rgcn_adequacy import RGCN
        torch_import_s=time.perf_counter()-import_start
        torch.set_num_threads(1); torch.use_deterministic_algorithms(True)
        if LABELS_SHA256 and sha(LABELS)!=LABELS_SHA256: raise ValueError('frozen R-GCN label map digest mismatch')
        labels=json.loads(LABELS.read_text()); load_t=time.perf_counter(); model=RGCN(len(labels)).cpu(); model.load_state_dict(torch.load(CHECKPOINT,map_location='cpu',weights_only=True)); model.eval(); model_load_s=time.perf_counter()-load_t
        if sha(CHECKPOINT)!=CHECKPOINT_SHA256: raise ValueError('frozen R-GCN checkpoint digest mismatch')
        def route(ex,g):
            t0=time.perf_counter(); x,a,target=graph_tensor_from_graph(g,ex,torch); adj_s=time.perf_counter()-t0
            t0=time.perf_counter()
            with torch.no_grad(): idx=int(model(x,a,torch.tensor([target])).argmax(-1).item())
            model_s=time.perf_counter()-t0
            t0=time.perf_counter(); pred=labels[idx].split(','); serialized=', '.join(pred); decode_s=time.perf_counter()-t0
            return pred,serialized,None,{'graph_or_adjacency_seconds':adj_s,'execution_seconds':model_s,'output_decode_serialize_seconds':decode_s}
        _=route(examples[0],graphs[0])
    else:
        from experiments.babi_task19.feasibility import build_graph,bfs,marker_propagation
        model_load_s=0.
        def route(ex,g):
            t0=time.perf_counter()
            if method=='bfs': pred,work=bfs(g,ex['source'],ex['target']); work={'expansions':work,'cap_hit':False}
            elif method=='marker': pred,work,capped=marker_propagation(g,ex['source'],ex['target']); work={'expansions':work,'cap_hit':capped}
            else: raise ValueError(method)
            execution_s=time.perf_counter()-t0; t0=time.perf_counter(); pred=pred or []; serialized=', '.join(pred); decode_s=time.perf_counter()-t0
            return pred,serialized,work,{'graph_or_adjacency_seconds':0.0,'execution_seconds':execution_s,'output_decode_serialize_seconds':decode_s}
    _=route(examples[0],graphs[0])
    # One unmeasured warmup per isolated method, then seven full paired passes.
    for rep in range(REPEATS):
        pred_rows=[]; times=[]; works=[]; parts=[]
        for i,ex in enumerate(examples):
            pred,serialized,work,part=route(ex,graphs[i]);
            pred_rows.append(pred); times.append(sum(part.values())+parser_s/len(examples)+graph_build_s/len(examples)); works.append(work); parts.append(part)
        if pass_predictions and pred_rows!=pass_predictions[0]: raise RuntimeError(f'{method}: nondeterministic outputs across timed passes')
        pass_predictions.append(pred_rows); route_times.append(times); component_times.append(parts)
        if rep==0: first_work=works
    preds=pass_predictions[0]
    rows=[]
    for i,(ex,pred) in enumerate(zip(examples,preds)):
        rows.append({'index':i,'story_id':int(ex['story_id']),'gold':ex['gold'],'prediction':pred,'correct':pred==ex['gold'],'seconds_per_pass':[route_times[r][i] for r in range(REPEATS)],'components_per_pass':[component_times[r][i] for r in range(REPEATS)],'search_work':first_work[i]})
    (out/'predictions_and_times.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows))
    learned_bytes=CHECKPOINT.stat().st_size if method=='rgcn' else 0
    summary={'method':method,'test_member':TEST_MEMBER,'test_member_sha256':hashlib.sha256(raw).hexdigest(),'test_questions':len(examples),'test_stories':len({e['story_id'] for e in examples}),'source_archive_sha256':sha(ARCHIVE),'input_parse_seconds_excluding_gold':parser_s,'input_parser_amortized_seconds_per_question':parser_s/len(examples),'graph_build_seconds_total_amortized_once':graph_build_s,'graph_build_amortized_seconds_per_question':graph_build_s/len(examples),'mean_route_component_seconds_per_question':{k:sum(p[k] for pass_parts in component_times for p in pass_parts)/(REPEATS*len(examples)) for k in ('graph_or_adjacency_seconds','execution_seconds','output_decode_serialize_seconds')},'worker_parse_startup_seconds':startup_parse_s,'torch_import_seconds':torch_import_s,'model_load_seconds':model_load_s,'worker_wall_seconds_including_repeats':time.perf_counter()-started,'repeats':REPEATS,'batch_size':1,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'serialized_learned_parameter_bytes':learned_bytes,'search_expansions_first_pass':sum(x['expansions'] for x in first_work if x is not None),'marker_cap_hits_first_pass':sum(bool(x['cap_hit']) for x in first_work if x is not None),'cpu_model':cpu_name(),'cpu_governor':governor(),'cpu_frequency_khz_at_worker_summary':current_khz(),'platform':platform.platform(),'python':platform.python_version(),'backend':'PyTorch CPU' if method=='rgcn' else 'Python CPU','torch':None if method!='rgcn' else __import__('torch').__version__,'threads':1,'precision':'float32 (model default)' if method=='rgcn' else 'Python scalar','energy':'NOT_MEASURED','accuracy':sum(x['correct'] for x in rows)/len(rows),'test_predictions_sha256':hashlib.sha256(('\n'.join(json.dumps(x['prediction'],separators=(',',':')) for x in rows)).encode()).hexdigest()}
    (out/'environment.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({'method':method,'n':len(rows),'accuracy':summary['accuracy'],'parse_seconds':parser_s,'peak_rss_kib':summary['peak_rss_kib']},indent=2))

def cluster_bounds(examples, values, seed, reps=10000):
    groups={}
    for ex,value in zip(examples,values): groups.setdefault(int(ex['story_id']),[]).append(value)
    ids=sorted(groups); rng=random.Random(seed); draws=[]
    for _ in range(reps):
        chosen=[rng.choice(ids) for _ in ids]; sample=[x for sid in chosen for x in groups[sid]]; draws.append(sum(sample)/len(sample))
    draws.sort(); return [draws[int(.025*(reps-1))],draws[int(.975*(reps-1))]]

def analyze(root:Path):
    summaries={}; rows={}
    for method in ('marker','bfs','rgcn'):
        d=root/'workers'/method; summaries[method]=json.loads((d/'environment.json').read_text()); rows[method]=[json.loads(x) for x in (d/'predictions_and_times.jsonl').read_text().splitlines()]
    ids=[int(x['story_id']) for x in rows['marker']]
    if any([int(x['story_id']) for x in rows[m]]!=ids for m in ('bfs','rgcn')): raise ValueError('worker example alignment mismatch')
    ex=[{'story_id':x['story_id']} for x in rows['marker']]
    acc={m:sum(x['correct'] for x in rows[m])/len(rows[m]) for m in rows}; acc['O']=1.0
    delta=[int(a['correct'])-int(b['correct']) for a,b in zip(rows['marker'],rows['rgcn'])]
    acc_ci=cluster_bounds(ex,delta,20261209)
    # Story-resample paired total service-path times, using seven-pass per-example means.
    tm={m:[sum(x['seconds_per_pass'])/len(x['seconds_per_pass']) for x in rows[m]] for m in rows}
    groups={}
    for i,sid in enumerate(ids): groups.setdefault(sid,[]).append(i)
    story_ids=sorted(groups); rng=random.Random(20261210); speed_draw=[]
    for _ in range(10000):
        chosen=[rng.choice(story_ids) for _ in story_ids]; ix=[i for sid in chosen for i in groups[sid]]
        speed_draw.append(sum(tm['rgcn'][i] for i in ix)/sum(tm['marker'][i] for i in ix))
    speed_draw.sort(); speed_ci=[speed_draw[249],speed_draw[9749]]
    speed=sum(tm['rgcn'])/sum(tm['marker'])
    q=summaries['rgcn']; m=summaries['marker']
    quality=(acc['marker']>=.95 and acc['rgcn']>=.95 and acc_ci[0]>-.01)
    size=m['serialized_learned_parameter_bytes']<=q['serialized_learned_parameter_bytes']; memory=m['peak_rss_kib']<=q['peak_rss_kib']
    h3_pass=quality and speed_ci[0]>=2.0 and size and memory
    if h3_pass: status='H3_PASS_NARROW_SYNTHETIC_TASK'
    elif acc_ci[1]<-.01 or acc['marker']<.95 or acc['rgcn']<.95 or speed_ci[1]<2.0 or not size or not memory: status='H3_FAIL_NARROW_SCREEN'
    else: status='H3_UNCERTAIN'
    result={'status':status,'primary_method':'marker','accuracy':acc,'marker_minus_rgcn_accuracy_95ci':acc_ci,'rgcn_over_marker_complete_path_speedup':speed,'speedup_story_cluster_95ci':speed_ci,'marker_model_bytes':m['serialized_learned_parameter_bytes'],'rgcn_checkpoint_bytes':q['serialized_learned_parameter_bytes'],'marker_peak_rss_kib':m['peak_rss_kib'],'rgcn_peak_rss_kib':q['peak_rss_kib'],'quality_gate':quality,'speed_gate':speed_ci[0]>=2.,'storage_gate':size,'memory_gate':memory,'criteria':{'minimum_each_accuracy':.95,'accuracy_noninferiority_margin':-.01,'minimum_speedup_lower_ci':2.0,'bootstrap_reps':10000,'quality_seed':20261209,'speed_seed':20261210},'method_throughput_qps':{m:len(rows[m])/sum(tm[m]) for m in rows},'method_mean_complete_path_ms_per_question':{m:1000*sum(tm[m])/len(tm[m]) for m in rows},'test_questions':len(ids),'test_stories':len(story_ids),'h1_h2_historical_causation':'NOT_TESTED'}
    (root/'analysis.json').write_text(json.dumps(result,indent=2)+'\n'); return result

def coordinator(out:Path,registered_commit:str):
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(); dirty=subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()
    if head!=registered_commit or dirty: raise RuntimeError(f'clean registered commit required: expected={registered_commit} actual={head} dirty={bool(dirty)}')
    if sha(ARCHIVE)!=EXPECTED_ARCHIVE_SHA256 or sha(CHECKPOINT)!=CHECKPOINT_SHA256 or sha(LABELS)!=LABELS_SHA256: raise ValueError('pinned source/model/class-map digest mismatch')
    if out.exists() and any(out.iterdir()): raise FileExistsError(out)
    out.mkdir(parents=True,exist_ok=True); workers=out/'workers'; workers.mkdir()
    methods=['marker','bfs','rgcn']; random.Random(20261209).shuffle(methods)
    order=[]
    for method in methods:
        wd=workers/method; cmd=[sys.executable,str(Path(__file__).resolve()),'--worker',method,'--run',str(wd)]
        proc=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True,check=True); order.append({'method':method,'command':cmd,'stdout':proc.stdout.strip()})
    analysis=analyze(out)
    (out/'run_manifest.json').write_text(json.dumps({'registered_commit':head,'orchestration_order_seed':20261209,'worker_order':order,'runner_sha256':sha(__file__),'checkpoint_sha256':sha(CHECKPOINT),'labels_sha256':sha(LABELS),'checkpoint_path':str(CHECKPOINT.relative_to(ROOT)),'source_archive_sha256':sha(ARCHIVE),'test_member':'post-access; see worker digests','test_member_previously_unopened':True},indent=2)+'\n')
    files=[]
    for p in sorted(out.rglob('*')):
        if p.is_file() and p.name!='SHA256SUMS': files.append(f'{sha(p)}  {p.relative_to(out).as_posix()}')
    (out/'SHA256SUMS').write_text('\n'.join(files)+'\n'); print(json.dumps(analysis,indent=2))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--run',type=Path); ap.add_argument('--registered-commit'); ap.add_argument('--worker',choices=['marker','bfs','rgcn']); a=ap.parse_args()
    if a.worker: worker(a.worker,a.run)
    else:
        if not a.run or not a.registered_commit: ap.error('coordinator requires --run and --registered-commit')
        coordinator(a.run,a.registered_commit)
if __name__=='__main__': main()
