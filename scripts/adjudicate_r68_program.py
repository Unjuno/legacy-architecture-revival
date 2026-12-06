#!/usr/bin/env python3
"""Frozen R68 per-program H3 confirmation gates."""
import argparse,json
from pathlib import Path
def load(p):return json.loads(Path(p).read_text())
def main():
 p=argparse.ArgumentParser();p.add_argument('--program-seed',type=int,required=True);p.add_argument('--dev-gate',required=True);p.add_argument('--extraction-audit',required=True);p.add_argument('--metrics',required=True);p.add_argument('--bootstrap',required=True);p.add_argument('--outcome-audit',required=True);p.add_argument('--memory-audit',required=True);p.add_argument('--memory',required=True);p.add_argument('--report',required=True);a=p.parse_args();dg=load(a.dev_gate);xa=load(a.extraction_audit);m=load(a.metrics);b=load(a.bootstrap);oa=load(a.outcome_audit);ma=load(a.memory_audit);mem=[json.loads(x) for x in Path(a.memory).read_text().splitlines() if x];errs=[];cells={}
 if dg.get('status')!='PASS_DEV_GATE' or not dg.get('confirmation_authorized'):status=dg.get('status','NOT_RUN_INVALID')
 elif any(x.get('status')!='PASS' for x in (xa,oa,ma)):status='NOT_RUN_AUDIT_FAILURE';errs.append('required_audit')
 elif m.get('study_id')!='R68' or m.get('split')!='confirmation' or m.get('program_seed')!=a.program_seed or b.get('study_id')!='R68' or b.get('program_seed')!=a.program_seed:status='NOT_RUN_INVALID';errs.append('identity')
 else:
  mrows={(int(x['program_seed']),x['route'],int(x['seed'])):x for x in mem};bad=[]
  for seed in (41,53,67):
   for route in ('teacher','marker','mlp'):
    item=mrows.get((a.program_seed,route,seed));expected=m.get({'teacher':'teacher_checkpoint_hashes','marker':'runtime_table_hashes','mlp':'mlp_checkpoint_hashes'}[route],{}).get(str(seed))
    if item is None or item.get('artifact_sha256')!=expected or item.get('data_sha256')!=m.get('data_sha256'):bad.append((seed,route))
  if bad:status='NOT_RUN_AUDIT_FAILURE';errs.append(f'memory_artifact_mismatch:{bad}')
  else:
   status='PASS'
   for seed in (41,53,67):
    sk=str(seed);v=m['per_seed'][sk];boot=b['bootstrap'][sk];route_time=m['timing'][sk];ratio=route_time['marker']['throughput_clusters_s']/route_time['mlp']['throughput_clusters_s'];t=mrows[(a.program_seed,'teacher',seed)];sym=mrows[(a.program_seed,'marker',seed)];nn=mrows[(a.program_seed,'mlp',seed)];acc=v
    teacher_ok=acc['teacher']['accuracy']>=.95;marker_ok=acc['marker']['accuracy']>=.95;mlp_ok=acc['mlp']['accuracy']>=.95;point=acc['marker']['accuracy']>=acc['mlp']['accuracy']-.01;ci=boot['ci95_pp'][1]<=1.;speed=ratio>=2.;size=v['marker_table_bytes']<=v['mlp_checkpoint_bytes'];rss=sym['peak_rss_kib']<=nn['peak_rss_kib']
    cells[sk]={'teacher_accuracy':acc['teacher']['accuracy'],'marker_accuracy':acc['marker']['accuracy'],'mlp_accuracy':acc['mlp']['accuracy'],'mlp_minus_marker_pp':boot['mlp_minus_marker_pp'],'ci95_pp':boot['ci95_pp'],'timing_marker_over_mlp':ratio,'marker_throughput_clusters_s':route_time['marker']['throughput_clusters_s'],'mlp_throughput_clusters_s':route_time['mlp']['throughput_clusters_s'],'marker_table_bytes':v['marker_table_bytes'],'mlp_checkpoint_bytes':v['mlp_checkpoint_bytes'],'marker_peak_rss_kib':sym['peak_rss_kib'],'mlp_peak_rss_kib':nn['peak_rss_kib'],'teacher_adequate':teacher_ok,'marker_accuracy_pass':marker_ok,'mlp_adequacy_pass':mlp_ok,'point_retention_pass':point,'paired_ci_pass':ci,'throughput_pass':speed,'size_pass':size,'rss_pass':rss}
    if not teacher_ok or not marker_ok or not mlp_ok or not point or not speed or not size or not rss:status='FAIL';errs.append(f'hard_gate:{seed}')
    elif not ci and status=='PASS':status='UNCERTAIN';errs.append(f'ci_boundary:{seed}')
 out={'study_id':'R68','program_seed':a.program_seed,'status':status,'per_seed':cells,'errors':errs,'overall_scope':'one of three fresh synthetic nonrecursive one-step programs','overall_goal_status':'ACTIVE'};dest=Path(a.report)
 if dest.exists():raise FileExistsError(dest)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'study_id':'R68','program_seed':a.program_seed,'status':status},sort_keys=True))
if __name__=='__main__':main()
