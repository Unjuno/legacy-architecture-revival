#!/usr/bin/env python3
"""Apply frozen H2/H3 quality, speed, artifact and isolated-RSS gates per program/seed/Q."""
import argparse,json
from pathlib import Path
def read(path): return json.loads(Path(path).read_text())
def main():
 p=argparse.ArgumentParser();p.add_argument('--metrics',required=True);p.add_argument('--bootstrap',required=True);p.add_argument('--memory-dir',required=True,help='Directory containing memory_{route}_seed{seed}.json for all three seeds and routes');p.add_argument('--report',required=True);a=p.parse_args();m=read(a.metrics);b=read(a.bootstrap); memory_dir=Path(a.memory_dir);errs=[];cells={}
 if m.get('study_id')!='R70' or m.get('split')!='confirmation' or b.get('status')!='PASS' or b.get('split')!='confirmation' or (m.get('program_seed'),m.get('query_count'))!=(b.get('program_seed'),b.get('query_count')): errs.append('identity_or_bootstrap')
 for seed in ('41','53','67'):
  mem={r:read(memory_dir/f'memory_{r}_seed{seed}.json') for r in ('teacher','marker','mlp')}
  for route,v in mem.items():
   if v.get('study_id')!='R70' or v.get('route')!=route or v.get('program_seed')!=m.get('program_seed') or v.get('seed')!=int(seed) or v.get('data_sha256')!=m.get('data_sha256') or v.get('clusters')!=600: errs.append(f'memory_identity:{route}:{seed}')
  x=b['per_seed'][seed]; artifact=m['per_seed'][seed]; rmem={r:int(mem[r]['peak_rss_kib']) for r in mem}; sizes={'teacher':artifact['teacher_checkpoint_bytes'],'marker':artifact['marker_table_bytes'],'mlp':artifact['mlp_checkpoint_bytes']};
  h2_quality=artifact['teacher']['accuracy']>=.95 and artifact['marker']['accuracy']>=.95 and artifact['marker']['accuracy']>=artifact['teacher']['accuracy']-.01 and x['teacher_minus_marker_pp']['ci95'][1]<=1
  h3_quality=artifact['mlp']['accuracy']>=.95 and artifact['marker']['accuracy']>=.95 and artifact['marker']['accuracy']>=artifact['mlp']['accuracy']-.01 and x['mlp_minus_marker_pp']['ci95'][1]<=1
  h2_speed=x['marker_speedup_vs_teacher']['ci95'][0]>=2; h3_speed=x['marker_speedup_vs_mlp']['ci95'][0]>=2
  h2_resources=sizes['marker']<=sizes['teacher'] and rmem['marker']<=rmem['teacher']; h3_resources=sizes['marker']<=sizes['mlp'] and rmem['marker']<=rmem['mlp']
  cells[seed]={'H2':{'status':'PASS' if h2_quality and h2_speed and h2_resources else 'FAIL','quality':h2_quality,'speed':h2_speed,'resources':h2_resources,'speed_ci95':x['marker_speedup_vs_teacher']['ci95'],'artifact_bytes':{'marker':sizes['marker'],'teacher':sizes['teacher']},'isolated_peak_rss_kib':{'marker':rmem['marker'],'teacher':rmem['teacher']}},'H3':{'status':'PASS' if h3_quality and h3_speed and h3_resources else 'FAIL','quality':h3_quality,'speed':h3_speed,'resources':h3_resources,'speed_ci95':x['marker_speedup_vs_mlp']['ci95'],'artifact_bytes':{'marker':sizes['marker'],'mlp':sizes['mlp']},'isolated_peak_rss_kib':{'marker':rmem['marker'],'mlp':rmem['mlp']}}}
 out={'study_id':'R70','program_seed':m.get('program_seed'),'query_count':m.get('query_count'),'status':'PASS' if not errs else 'FAIL','errors':errs,'per_seed':cells,'H2_program_status':'PASS' if all(v['H2']['status']=='PASS' for v in cells.values()) and not errs else 'FAIL','H3_program_status':'PASS' if all(v['H3']['status']=='PASS' for v in cells.values()) and not errs else 'FAIL','metrics_sha256':__import__('hashlib').sha256(Path(a.metrics).read_bytes()).hexdigest(),'bootstrap_sha256':__import__('hashlib').sha256(Path(a.bootstrap).read_bytes()).hexdigest()}; dest=Path(a.report)
 if dest.exists(): raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R70','program_seed':m.get('program_seed'),'Q':m.get('query_count'),'H2':out['H2_program_status'],'H3':out['H3_program_status']},sort_keys=True))
 if errs: raise SystemExit(1)
if __name__=='__main__':main()
