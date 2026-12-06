#!/usr/bin/env python3
"""Evaluate frozen R65 v3 teacher and extracted rule tables across R66b sizes."""
import argparse,hashlib,json,os,platform,sys,time
from pathlib import Path
for _name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
 os.environ[_name]='1'
import numpy as np,torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'experiments/r65_neural_to_rule'))
from model_v3 import QueryMarkedRGCN,collate_queries
from runtime import answer_queries
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--data-audit',required=True);p.add_argument('--teacher-dir',default='results/r65_neural_to_rule_h2_20261206_r3/teacher');p.add_argument('--extraction',default='results/r65_neural_to_rule_h2_20261206_r3/extraction/extracted_rules.json');p.add_argument('--config',default='experiments/r65_neural_to_rule/r66b_scale_config.json');p.add_argument('--output',required=True);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());tp=Path(a.teacher_dir);ep=Path(a.extraction)
 if cfg.get('study_id')!='R66b' or cfg['hidden_program_seed']!=cfg['teacher_program_seed']:raise RuntimeError('R66b config does not hold the teacher program fixed')
 manifest=json.loads((Path(a.data).parent/'manifest.json').read_text())
 audit=json.loads(Path(a.data_audit).read_text())
 if manifest.get('hidden_program_seed')!=cfg['teacher_program_seed'] or manifest.get('study_id')!='R66b':raise RuntimeError('input data program/study does not match frozen R66b config')
 if manifest.get('config_sha256')!=sha(a.config) or manifest.get('data_sha256')!=sha(a.data):raise RuntimeError('input data/config hash does not match audited manifest')
 if audit.get('study_id')!='R66b' or audit.get('status')!='PASS' or audit.get('data_sha256')!=sha(a.data) or audit.get('extracted_table_matches_oracle') is not True:raise RuntimeError('scoring gate requires the passing matching-program data audit')
 for s,h in cfg['teacher_checkpoint_sha256'].items():
  if sha(tp/'models'/f'rgcn_seed{s}.pt')!=h:raise RuntimeError('teacher checkpoint hash mismatch '+s)
 if sha(ep)!=cfg['extracted_rules_sha256']:raise RuntimeError('extraction hash mismatch')
 rows=[json.loads(x) for x in Path(a.data).read_text().splitlines() if x];raw=Path(a.data).read_text().splitlines();ext=json.loads(ep.read_text());oracle=json.loads((Path(a.data).parent/'oracle_rule_table.json').read_text());oracle_rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in oracle['rules']]
 training=json.loads((tp/'teacher_training.json').read_text());torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);allpred=[];out={'study_id':'R66b','data_sha256':sha(a.data),'data_audit_sha256':sha(a.data_audit),'config_sha256':sha(a.config),'evaluation_source_sha256':sha(Path(__file__)),'teacher_checkpoints':{s:{'sha256':sha(tp/'models'/f'rgcn_seed{s}.pt'),'bytes':(tp/'models'/f'rgcn_seed{s}.pt').stat().st_size} for s in cfg['teacher_seeds']},'extracted_rules_sha256':sha(ep),'extracted_rules_bytes':ep.stat().st_size,'offline_teacher_training_seconds':training['training_wall_seconds'],'extraction_wall_time':'NOT_MEASURED_IN_R65','platform':platform.platform(),'processor':platform.processor(),'python':sys.version,'torch':torch.__version__,'numpy':np.__version__,'threads':torch.get_num_threads(),'energy':'NOT_MEASURED','per_seed':{}}
 for seed in cfg['teacher_seeds']:
  sk=str(seed);rules=[(int(x['body1']),int(x['body2']),int(x['head'])) for x in ext['seeds'][sk]['rules']];model=QueryMarkedRGCN(hidden=64);model.load_state_dict(torch.load(tp/'models'/f'rgcn_seed{seed}.pt',map_location='cpu',weights_only=True));model.eval();metrics={};preds={}
  for n in cfg['entity_counts']:
   block=[r for r in rows if len(r['entities'])==n];gold=[];tall=[];sall=[];oall=[];cl=[]
   for row in block:
    with torch.no_grad(): logits=model(*collate_queries([row])[:-1]).detach().cpu().numpy()
    t=[float(z)>=0 for z in logits];qs=[(q['source'],q['relation'],q['target']) for q in row['queries']];s=answer_queries(row['edges'],rules,qs);o=answer_queries(row['edges'],oracle_rules,qs);g=[q['answer']=='TRUE' for q in row['queries']];gold.extend(g);tall.extend(t);sall.extend(s);oall.extend(o);cl.append((sum(x==y for x,y in zip(t,g))/len(g),sum(x==y for x,y in zip(s,g))/len(g),sum(x==y for x,y in zip(o,g))/len(g)))
   metrics[str(n)]={'clusters':len(block),'teacher_accuracy':float(np.mean(np.asarray(tall)==np.asarray(gold))),'student_accuracy':float(np.mean(np.asarray(sall)==np.asarray(gold))),'oracle_accuracy':float(np.mean(np.asarray(oall)==np.asarray(gold))),'teacher_cluster_accuracy':[x[0] for x in cl],'student_cluster_accuracy':[x[1] for x in cl]}
   qpg=cfg['queries_per_graph']
   for row,t,s,o in zip(block,[tall[i:i+qpg] for i in range(0,len(tall),qpg)],[sall[i:i+qpg] for i in range(0,len(sall),qpg)],[oall[i:i+qpg] for i in range(0,len(oall),qpg)]):
    for q,tv,sv,ov in zip(row['queries'],t,s,o):allpred.append({'seed':seed,'cluster_id':row['cluster_id'],'entity_count':len(row['entities']),'query_id':q['query_id'],'gold':q['answer'],'teacher':'TRUE' if tv else 'FALSE','student':'TRUE' if sv else 'FALSE','oracle':'TRUE' if ov else 'FALSE'})
   # Complete request timing at this size, with 20 request warmup.
   subset=[(line,row) for line,row in zip(raw,rows) if len(row['entities'])==n];
   def tr(line):
    row=json.loads(line)
    with torch.no_grad():z=model(*collate_queries([row])[:-1]).detach().cpu().numpy()
    return [float(x)>=0 for x in z]
   def sr(line):
    row=json.loads(line);return answer_queries(row['edges'],rules,[(q['source'],q['relation'],q['target']) for q in row['queries']])
   for line,_ in subset[:20]:tr(line);sr(line)
   timing={};samples={'teacher':[],'student':[]}
   for rep in range(cfg['runtime']['timing_repeats']):
    for i,(line,_) in enumerate(subset):
     order=('teacher','student') if (rep+i)%2==0 else ('student','teacher')
     for name in order:
      fn=tr if name=='teacher' else sr;t0=time.perf_counter_ns();fn(line);samples[name].append((time.perf_counter_ns()-t0)/1e6)
   for name in ('teacher','student'):
    xs=samples[name];timing[name]={'samples_ms':xs,'p50_ms':float(np.quantile(xs,.5)),'p95_ms':float(np.quantile(xs,.95)),'throughput_clusters_s':1000/float(np.mean(xs))}
   metrics[str(n)]['timing']=timing
  out['per_seed'][sk]=metrics
 expected=len(rows)*cfg['queries_per_graph']*len(cfg['teacher_seeds']);keys={(x['seed'],x['query_id']) for x in allpred}
 if len(allpred)!=expected or len(keys)!=expected:raise RuntimeError(f'prediction row invariant failed: rows={len(allpred)} unique={len(keys)} expected={expected}')
 outpath=Path(a.output);predp=outpath.with_name('predictions.jsonl')
 if outpath.exists() or predp.exists():raise FileExistsError('refusing to overwrite R66b evaluation artifacts')
 outpath.parent.mkdir(parents=True,exist_ok=True);tmp_metrics=outpath.with_suffix(outpath.suffix+'.tmp');tmp_predictions=predp.with_suffix(predp.suffix+'.tmp');tmp_metrics.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');tmp_predictions.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in allpred));tmp_metrics.replace(outpath);tmp_predictions.replace(predp);print(json.dumps({'rows':len(allpred),'seeds':cfg['teacher_seeds'],'sizes':cfg['entity_counts'],'status':'EVALUATED'},sort_keys=True))
if __name__=='__main__':main()
