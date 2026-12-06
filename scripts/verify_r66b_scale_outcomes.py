#!/usr/bin/env python3
"""Independent replay of R66 predictions, per-size metrics and timed samples."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np,torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r65_neural_to_rule'))
from model_v3 import QueryMarkedRGCN,collate_queries
from runtime import answer_queries
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--data-audit',required=True);p.add_argument('--predictions',required=True);p.add_argument('--metrics',required=True);p.add_argument('--bootstrap',required=True);p.add_argument('--teacher-dir',default='results/r65_neural_to_rule_h2_20261206_r3/teacher');p.add_argument('--extraction',default='results/r65_neural_to_rule_h2_20261206_r3/extraction/extracted_rules.json');p.add_argument('--config',default='experiments/r65_neural_to_rule/r66b_scale_config.json');p.add_argument('--report',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());rows=read(a.data);saved=read(a.predictions);met=json.loads(Path(a.metrics).read_text());boot=json.loads(Path(a.bootstrap).read_text());audit=json.loads(Path(a.data_audit).read_text());ex=json.loads(Path(a.extraction).read_text());oracle_rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in json.loads((Path(a.data).parent/'oracle_rule_table.json').read_text())['rules']];errors=[];lookup={(int(x['seed']),x['query_id']):x for x in saved};replayed={};torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
 if audit.get('status')!='PASS' or audit.get('data_sha256')!=sha(a.data) or met.get('data_audit_sha256')!=sha(a.data_audit):errors.append('data_audit_provenance')
 if audit.get('teacher_program_seed')!=cfg['teacher_program_seed'] or met.get('extracted_rules_sha256')!=sha(a.extraction):errors.append('teacher_program_or_extraction_provenance')
 if len(saved)!=len(rows)*cfg['queries_per_graph']*len(cfg['teacher_seeds']):errors.append('prediction_count')
 for seed in cfg['teacher_seeds']:
  if met.get('teacher_checkpoints',{}).get(str(seed),{}).get('sha256')!=cfg['teacher_checkpoint_sha256'][str(seed)]:errors.append(f'teacher_checkpoint_provenance:{seed}')
  key=str(seed);rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in ex['seeds'][key]['rules']];model=QueryMarkedRGCN(hidden=64);model.load_state_dict(torch.load(Path(a.teacher_dir)/'models'/f'rgcn_seed{seed}.pt',map_location='cpu',weights_only=True));model.eval()
  for n in cfg['entity_counts']:
   block=[r for r in rows if len(r['entities'])==n];tc=sc=oc=total=0;diff=[];teacher_cluster=[];student_cluster=[]
   for row in block:
    with torch.no_grad():logits=model(*collate_queries([row])[:-1]).detach().cpu().numpy()
    t=[float(z)>=0 for z in logits];qs=[(q['source'],q['relation'],q['target']) for q in row['queries']];s=answer_queries(row['edges'],rules,qs);o=answer_queries(row['edges'],oracle_rules,qs);g=[q['answer']=='TRUE' for q in row['queries']];ct=sum(x==y for x,y in zip(t,g));cs=sum(x==y for x,y in zip(s,g));co=sum(x==y for x,y in zip(o,g));tc+=ct;sc+=cs;oc+=co;total+=len(g);diff.append(ct/len(g)-cs/len(g));teacher_cluster.append(ct/len(g));student_cluster.append(cs/len(g))
    got=met['per_seed'][key][str(n)]
    for name,val in [('teacher_accuracy',tc/total),('student_accuracy',sc/total),('oracle_accuracy',oc/total)]:
     if not np.isclose(got[name],val,atol=1e-12):errors.append(f'metric:{seed}:{n}:{name}')
    if oc!=total:errors.append(f'oracle:{seed}:{n}')
    if not np.allclose(got['teacher_cluster_accuracy'],teacher_cluster,atol=1e-12) or not np.allclose(got['student_cluster_accuracy'],student_cluster,atol=1e-12):errors.append(f'cluster_metrics:{seed}:{n}')
    for route in ('teacher','student'):
     timing=got['timing'][route];samples=timing['samples_ms']
     if len(samples)!=cfg['rows_per_size']*cfg['runtime']['timing_repeats']:errors.append(f'timing_count:{seed}:{n}:{route}')
     if not np.isclose(timing['throughput_clusters_s'],1000/np.mean(samples),rtol=1e-10):errors.append(f'timing_mean:{seed}:{n}:{route}')
     if not np.isclose(timing['p50_ms'],np.quantile(samples,.5),rtol=1e-10) or not np.isclose(timing['p95_ms'],np.quantile(samples,.95),rtol=1e-10):errors.append(f'timing_quantile:{seed}:{n}:{route}')
    # Every saved row is checked against the independently recomputed prediction.
    cluster_diffs=[]
    for row in block:
     with torch.no_grad():z=model(*collate_queries([row])[:-1]).detach().cpu().numpy()
     t=[float(x)>=0 for x in z];s=answer_queries(row['edges'],rules,[(q['source'],q['relation'],q['target']) for q in row['queries']]);gold=[q['answer']=='TRUE' for q in row['queries']];cluster_diffs.append(sum(x==y for x,y in zip(t,gold))/len(gold)-sum(x==y for x,y in zip(s,gold))/len(gold))
     for q,tv,sv in zip(row['queries'],t,s):
      x=lookup.get((seed,q['query_id']))
      ov=answer_queries(row['edges'],oracle_rules,[(q['source'],q['relation'],q['target'])])[0]
      if x is None or x['cluster_id']!=row['cluster_id'] or x['entity_count']!=n or x['gold']!=q['answer'] or x['teacher']!=('TRUE' if tv else 'FALSE') or x['student']!=('TRUE' if sv else 'FALSE') or x['oracle']!=('TRUE' if ov else 'FALSE'):errors.append(f'prediction:{seed}:{q["query_id"]}')
    replayed[(seed,n)]=cluster_diffs
 # Recompute all stratified percentile draws with one continuously advancing RNG.
 rng=np.random.default_rng(cfg['bootstrap']['seed'])
 for seed in cfg['teacher_seeds']:
  for n in cfg['entity_counts']:
   d=np.asarray(replayed[(seed,n)]);draws=np.empty(cfg['bootstrap']['resamples'])
   for i in range(len(draws)):draws[i]=np.mean(d[rng.integers(0,len(d),len(d))])
   got=boot['per_seed'][str(seed)][str(n)]
   if len(got['bootstrap_draws'])!=len(draws) or not np.allclose(got['bootstrap_draws'],draws,rtol=0,atol=1e-15):errors.append(f'bootstrap_draws:{seed}:{n}')
   if not np.allclose(got['ci95_pp'],[np.quantile(draws,.025)*100,np.quantile(draws,.975)*100],rtol=0,atol=1e-12):errors.append(f'bootstrap_ci:{seed}:{n}')
 out={'study_id':'R66b','status':'PASS' if not errors else 'FAIL','errors':len(errors),'first_errors':errors[:100],'rows_replayed':len(rows),'prediction_rows':len(saved),'sizes':cfg['entity_counts'],'source_sha256':sha(Path(__file__))};report=Path(a.report)
 if report.exists():raise FileExistsError(f'refusing to overwrite verification report: {report}')
 report.parent.mkdir(parents=True,exist_ok=True);report.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
