#!/usr/bin/env python3
"""Frozen per-program × Q × seed R69 confirmation adjudication."""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--metrics',required=True);p.add_argument('--bootstrap',required=True);p.add_argument('--replay',required=True);p.add_argument('--memory-jsonl',required=True);p.add_argument('--output',required=True);a=p.parse_args();m=json.loads(Path(a.metrics).read_text());b=json.loads(Path(a.bootstrap).read_text());r=json.loads(Path(a.replay).read_text());cfg=json.loads((ROOT/'experiments/r69_query_density/config.json').read_text());mem=[json.loads(x) for x in Path(a.memory_jsonl).read_text().splitlines() if x];errors=[];cells={}
 by={(x['seed'],x['route']):x for x in mem}
 if len(by)!=len(mem) or set(by)!={(seed,route) for seed in cfg['model_seeds'] for route in ('marker','mlp')}:errors.append('memory_coverage')
 if any(x.get('data_sha256')!=m.get('data_sha256') or x.get('query_count')!=m.get('query_count') or x.get('program_seed')!=m.get('program_seed') or x.get('stage')!='confirmation' for x in mem):errors.append('memory_data_identity')
 for x in mem:
  exp=cfg['r68_artifacts'][str(m['program_seed'])]['table_sha256'] if x['route']=='marker' else cfg['r68_artifacts'][str(m['program_seed'])]['mlp_sha256'][str(x['seed'])]
  if x.get('artifact_sha256')!=exp:errors.append(f"memory_artifact_identity:{x.get('seed')}:{x.get('route')}")
 for seed in cfg['model_seeds']:
  sk=str(seed);mm=m['per_seed'][sk];bb=b['bootstrap'][sk];mc=mm['marker'];lc=mm['mlp'];quality=[];speed=[]
  for route,x in [('marker',mc),('mlp',lc)]:
   if x['accuracy']<cfg['criteria']['route_accuracy_min']:quality.append('FAIL')
  if (mc['accuracy']-lc['accuracy'])*100 < -cfg['criteria']['marker_margin_pp']:quality.append('FAIL')
  ci=bb['accuracy_ci95_pp']
  if ci[1]>cfg['criteria']['accuracy_ci_upper_pp']:quality.append('FAIL')
  if r.get('status')!='PASS':errors.append('replay_failed');replay_status='FAIL'
  else:replay_status='PASS'
  integrity_status='FAIL' if errors else 'PASS'
  sc=bb['speed_ci95']
  if sc[1]<cfg['criteria']['speed_ratio_ci_lower']:speed_status='FAIL'
  elif sc[0]>=cfg['criteria']['speed_ratio_ci_lower']:speed_status='PASS'
  else:speed_status='UNCERTAIN'
  mr=by.get((seed,'marker'));lr=by.get((seed,'mlp'))
  if not mr or not lr:memory_status='NOT_RUN'
  else:
   memory_status='PASS'
   for x in (mr,lr):
    if x['clusters']!=m['rows'] or x['queries']!=m['rows']*m['query_count']:memory_status='FAIL'
   if mr['artifact_bytes']>lr['artifact_bytes'] or mr['peak_rss_kib']>lr['peak_rss_kib']:memory_status='FAIL'
   if mr.get('imports_torch') or mr.get('imports_numpy'):memory_status='FAIL'
  qual='FAIL' if 'FAIL' in quality else 'PASS'
  statuses=[qual,speed_status,memory_status,replay_status,integrity_status]; status='FAIL' if 'FAIL' in statuses else ('NOT_RUN' if 'NOT_RUN' in statuses else ('UNCERTAIN' if 'UNCERTAIN' in statuses else 'PASS'))
  cells[sk]={'status':status,'quality_status':qual,'speed_status':speed_status,'memory_status':memory_status,'replay_status':replay_status,'integrity_status':integrity_status,'accuracy_marker':mc['accuracy'],'accuracy_mlp':lc['accuracy'],'accuracy_diff_mlp_minus_marker_pp':bb['accuracy_mlp_minus_marker_pp'],'accuracy_ci95_pp':ci,'speed_mlp_over_marker':bb['speed_mlp_over_marker'],'speed_ci95':sc,'marker_bytes':mc['artifact_bytes'],'mlp_bytes':lc['artifact_bytes'],'marker_peak_rss_kib':mr['peak_rss_kib'] if mr else None,'mlp_peak_rss_kib':lr['peak_rss_kib'] if lr else None}
 statuses=[v['status'] for v in cells.values()];fam='FAIL' if 'FAIL' in statuses else ('NOT_RUN' if 'NOT_RUN' in statuses else ('UNCERTAIN' if 'UNCERTAIN' in statuses else 'PASS'))
 out={'study_id':'R69','program_seed':m['program_seed'],'query_count':m['query_count'],'status':fam,'seed_cells':cells,'metrics_sha256':__import__('hashlib').sha256(Path(a.metrics).read_bytes()).hexdigest(),'bootstrap_sha256':__import__('hashlib').sha256(Path(a.bootstrap).read_bytes()).hexdigest(),'replay_sha256':__import__('hashlib').sha256(Path(a.replay).read_bytes()).hexdigest(),'memory_sha256':__import__('hashlib').sha256(Path(a.memory_jsonl).read_bytes()).hexdigest()};dest=Path(a.output)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R69','program_seed':m['program_seed'],'query_count':m['query_count'],'status':fam},sort_keys=True))
if __name__=='__main__':main()
