#!/usr/bin/env python3
"""Independent correctness and paired theory-cluster bootstrap for R84."""
from __future__ import annotations

import argparse
import hashlib
import json
import numpy as np
from collections import deque
from pathlib import Path


def read(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def reachable(edges, facts, target):
    adj = [[] for _ in range(16)]
    for a, b in edges: adj[a].append(b)
    seen = set(facts); todo = deque(facts)
    while todo:
        node = todo.popleft()
        for nxt in adj[node]:
            if nxt not in seen:
                seen.add(nxt); todo.append(nxt)
    return int(target in seen)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(); p.add_argument('--inputs',type=Path,required=True); p.add_argument('--gold',type=Path,required=True); p.add_argument('--subsets',type=Path,required=True); p.add_argument('--marker',type=Path,required=True); p.add_argument('--mlp',type=Path,required=True); p.add_argument('--route-report',type=Path,required=True); p.add_argument('--models',type=Path,required=True); p.add_argument('--q',type=int,choices=[1,16,64,256],required=True); p.add_argument('--report',type=Path,required=True); a=p.parse_args()
    inputs=read(a.inputs); gold=read(a.gold); subsets=read(a.subsets)
    route_report=json.loads(a.route_report.read_text(encoding='utf-8'))
    if route_report.get('status')!='ROUTE_TIMING_ONLY_UNSCORED' or route_report.get('gold_opened') is not False:
        raise ValueError('route timing report invalid or gold opened during inference')
    latest={name:max((x for x in route_report['results'] if x['route']==name),key=lambda x:x['repeat']) for name in ('marker','mlp_seed17','mlp_seed29','mlp_seed43')}
    marker=read(Path(latest['marker']['output_path']))
    mlp_by_seed={seed:read(Path(latest[f'mlp_seed{seed}']['output_path'])) for seed in (17,29,43)}
    if not (len(inputs)==len(gold)==len(subsets)==len(marker)==1000 and all(len(rows)==1000 for rows in mlp_by_seed.values())): raise ValueError('theory row counts mismatch')
    gold_by_theory={x['theory_id']:x for x in gold}; subset_by_theory={x['theory_id']:set(x['query_ids_by_q'][str(a.q)]) for x in subsets}
    outcomes=[]; seed_correct={s:0 for s in (17,29,43)}; seed_total=0
    for idx, inp in enumerate(inputs):
        tid=inp['theory_id']; g=gold_by_theory[tid]; expected={x['query_id']:x for x in g['gold']}; chosen=subset_by_theory[tid]
        for route_rows, name in [(marker[idx],'marker')]+[(rows[idx],f'mlp{seed}') for seed,rows in mlp_by_seed.items()]:
            if route_rows['theory_id']!=tid: raise ValueError(f'{name} theory order mismatch')
        m={x['query_id']:x['prediction'] for x in marker[idx]['answers']}
        n_by_seed={seed:{x['query_id']:x['prediction'] for x in rows[idx]['answers']} for seed,rows in mlp_by_seed.items()}
        if set(m)!=chosen or any(set(n)!=chosen for n in n_by_seed.values()): raise ValueError(f'Q subset output mismatch {tid}')
        good_m=0; good_n_by_seed={seed:0 for seed in n_by_seed}
        for qid in chosen:
            q=next(q for q in inp['queries'] if q['query_id']==qid); y=reachable(inp['edges'],q['facts'],q['target'])
            if expected[qid]['label']!=y: raise ValueError(f'gold oracle mismatch {tid}/{qid}')
            if m[qid] not in (0,1) or any(n[qid] not in (0,1) for n in n_by_seed.values()): raise ValueError('nonbinary output')
            good_m += m[qid]==y
            for seed in n_by_seed: good_n_by_seed[seed] += n_by_seed[seed][qid]==y
        outcomes.append((idx//200,good_m/len(chosen),sum(good_n_by_seed.values())/(len(chosen)*3),tid))
        seed_total += len(chosen)
        for seed in good_n_by_seed: seed_correct[seed] += good_n_by_seed[seed]
    if route_report.get('Q') != a.q or route_report.get('repeats',0) < 5 or len(route_report.get('results',[])) != route_report.get('repeats',0)*4:
        raise ValueError('route report has incomplete repeat coverage')
    timing_reps={}
    output_hashes={}
    for row in route_report['results']:
        output_hashes.setdefault(row['route'],set()).add(row.get('output_sha256'))
        timing_path=Path(row['timings_path'])
        if sha(timing_path)!=row.get('timings_sha256'):
            raise ValueError('raw timing checksum mismatch')
        timing_reps.setdefault(row['route'],{})[row['repeat']]=read(Path(row['timings_path']))
        if len(timing_reps[row['route']][row['repeat']]) != 1000:
            raise ValueError('incomplete per-theory timing coverage')
        if row.get('process_start') != 'exec' or row.get('peak_rss_vmhwm_kib',0) <= 0 or row.get('peak_rss_ru_maxrss_kib',0) <= 0:
            raise ValueError('missing worker provenance or RSS observation')
        if row.get('rss_crosscheck_abs_diff_kib') is None or row['rss_crosscheck_abs_diff_kib'] > max(2048, 0.10 * row['peak_rss_ru_maxrss_kib']):
            raise ValueError('VmHWM and ru_maxrss cross-check failed')
    common_repeats=set(timing_reps.get('marker',{})) & set.intersection(*(set(timing_reps.get(f'mlp_seed{s}',{})) for s in (17,29,43)))
    if not common_repeats: raise ValueError('no paired route timing repeats')
    if any(len(values)!=1 for values in output_hashes.values()): raise ValueError('route predictions differ across repeated runs')
    rng=np.random.default_rng(8401); reps=20000; diffs=[]; speed=[]
    clusters=[[x for x in outcomes if x[0]==c] for c in range(5)]
    for _ in range(reps):
        selected=[]
        for cluster in clusters: selected.extend(cluster[i] for i in rng.integers(0,len(cluster),len(cluster)))
        diffs.append(sum(x[1]-x[2] for x in selected)/len(selected))
        tids=[x[3] for x in selected]
        rep_ratios=[]
        for rep in sorted(common_repeats):
            mt={x['theory_id']:x['elapsed_ns'] for x in timing_reps['marker'][rep]}
            nt_by_seed={s:{x['theory_id']:x['elapsed_ns'] for x in timing_reps[f'mlp_seed{s}'][rep]} for s in (17,29,43)}
            if any(set(mt)!=set(nt) for nt in nt_by_seed.values()) or set(mt)!=set(tids): raise ValueError('paired timing theory IDs mismatch')
            neural=sum(sum(nt[t] for t in tids) for nt in nt_by_seed.values())/3
            rep_ratios.append(neural/max(1,sum(mt[t] for t in tids)))
        speed.append(float(np.median(rep_ratios)))
    diffs.sort(); point=sum(x[1]-x[2] for x in outcomes)/len(outcomes)
    speed.sort(); ratio_point=float(np.median([sum(sum(x['elapsed_ns'] for x in timing_reps[f'mlp_seed{s}'][rep]) for s in (17,29,43))/3/max(1,sum(x['elapsed_ns'] for x in timing_reps['marker'][rep])) for rep in sorted(common_repeats)]))
    accuracy_ci=[diffs[int(.025*reps)],diffs[int(.975*reps)]]; speed_ci=[speed[int(.025*reps)],speed[int(.975*reps)]]
    pass_gate=all(x[1]==1.0 for x in outcomes) and accuracy_ci[0]>-0.01 and speed_ci[0]>=2.0
    fail_gate=accuracy_ci[1]<-0.01 or speed_ci[1]<2.0
    decision='PASS' if pass_gate else ('FAIL' if fail_gate else 'UNCERTAIN')
    rss_measured=True
    rss_by_route={route:max(x['peak_rss_vmhwm_kib'] for x in route_report['results'] if x['route']==route) for route in ('marker','mlp_seed17','mlp_seed29','mlp_seed43')}
    memory_pass=all(rss_by_route['marker'] <= rss_by_route[f'mlp_seed{s}'] for s in (17,29,43))
    model_manifest=json.loads((a.models/'training_manifest.json').read_text(encoding='utf-8'))
    model_params={}; model_bytes={}
    for row in model_manifest['models']:
        with np.load(a.models/row['weights'],allow_pickle=False) as archive:
            model_params[row['seed']]=sum(int(archive[k].size) for k in archive.files)
            model_bytes[row['seed']]=sum(int(archive[k].nbytes) for k in archive.files)
    parameter_pass=all(model_params[s]>0 for s in (17,29,43))
    if set(model_params)!={17,29,43} or not parameter_pass:
        raise ValueError('model parameter accounting missing a registered seed')
    fail_gate=fail_gate or not memory_pass
    pass_gate=pass_gate and memory_pass and parameter_pass
    decision='PASS' if pass_gate else ('FAIL' if fail_gate else 'UNCERTAIN')
    report={'status':'PASS_INDEPENDENT_PREDICTION_AND_BOOTSTRAP','H3_decision':decision,'Q':a.q,'theories':len(outcomes),'marker_accuracy':sum(x[1] for x in outcomes)/len(outcomes),'mlp_accuracy':sum(x[2] for x in outcomes)/len(outcomes),'mlp_seed_accuracy':{str(s):seed_correct[s]/seed_total for s in seed_correct},'paired_difference':point,'paired_difference_ci95':accuracy_ci,'bootstrap_replicates':reps,'bootstrap_seed':8401,'cluster_unit':'theory resampled within five fixed generator-seed clusters','inputs_sha256':sha(a.inputs),'gold_sha256':sha(a.gold),'marker_sha256':sha(a.marker),'mlp_sha256':sha(a.mlp),'marker_exact':all(x[1]==1.0 for x in outcomes),'speed_point_ratio_mlp_over_marker':ratio_point,'speed_ratio_ci95':speed_ci,'speed_gate_pass':speed_ci[0]>=2.0,'learned_parameters':model_params,'model_state_bytes':model_bytes,'parameter_gate_pass':parameter_pass,'peak_rss_kib':rss_by_route,'memory_gate_pass':memory_pass}
    a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n',encoding='utf-8'); print(json.dumps(report,indent=2,sort_keys=True))

if __name__=='__main__': main()
