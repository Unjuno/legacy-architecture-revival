#!/usr/bin/env python3
"""Apply the frozen R65 v3 confirmation gates to audited artifacts."""
import argparse,json
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--metrics',required=True);p.add_argument('--outcome-audit',required=True);p.add_argument('--memory-audit',required=True);p.add_argument('--memory-measurements',required=True);p.add_argument('--report',required=True);a=p.parse_args()
 m=json.loads(Path(a.metrics).read_text());oa=json.loads(Path(a.outcome_audit).read_text());ma=json.loads(Path(a.memory_audit).read_text());mem=[json.loads(x) for x in Path(a.memory_measurements).read_text().splitlines() if x.strip()];fail=[];uncertain=[];not_adj=[];per={}
 if oa.get('status')!='PASS' or ma.get('status')!='PASS':not_adj.append('independent_audit_not_pass')
 memmap={(int(x['seed']),x['route']):int(x['peak_rss_kib']) for x in mem}
 for seed,row in m['per_seed'].items():
  teacher=float(row['teacher_accuracy']);student=float(row['student_accuracy']);oracle=float(row['oracle_accuracy']);lo,hi=map(float,row['teacher_minus_student_ci95']);tt=m['timing'][seed]['teacher'];st=m['timing'][seed]['student'];ratio=float(st['throughput_clusters_s'])/float(tt['throughput_clusters_s']);size=m['rule_table_sizes'][seed];agg=3*int(size['teacher_checkpoint_bytes']);rss_t=memmap.get((int(seed),'teacher'));rss_s=memmap.get((int(seed),'student'))
  checks={'teacher_accuracy_at_least_95pct':teacher>=.95,'student_within_1pp_point':(teacher-student)<=.01,'paired_ci_upper_at_most_1pp':hi<=.01,'student_throughput_at_least_2x':ratio>=2.0,'student_table_not_larger_than_aggregate_checkpoints':int(size['rule_table_json_bytes'])<=agg,'student_isolated_peak_rss_not_above_teacher':rss_t is not None and rss_s is not None and rss_s<=rss_t,'oracle_accuracy_100pct':oracle==1.0}
  per[seed]={'teacher_accuracy':teacher,'student_accuracy':student,'oracle_accuracy':oracle,'teacher_minus_student_ci95': [lo,hi],'throughput_ratio_student_over_teacher':ratio,'rule_table_bytes':int(size['rule_table_json_bytes']),'aggregate_teacher_checkpoint_bytes':agg,'teacher_peak_rss_kib':rss_t,'student_peak_rss_kib':rss_s,'checks':checks}
  if not checks['oracle_accuracy_100pct']:not_adj.append(f'oracle_invalid:{seed}')
  if not checks['teacher_accuracy_at_least_95pct'] or not checks['student_within_1pp_point'] or not checks['student_throughput_at_least_2x'] or not checks['student_table_not_larger_than_aggregate_checkpoints'] or not checks['student_isolated_peak_rss_not_above_teacher']:fail.append(f'frozen_gate_fail:{seed}')
  elif not checks['paired_ci_upper_at_most_1pp']:uncertain.append(f'quality_ci_crosses_1pp:{seed}')
 if not_adj:decision='NOT_ADJUDICATED'
 elif fail:decision='FAIL'
 elif uncertain:decision='UNCERTAIN'
 else:decision='PASS'
 out={'status':decision,'protocol':'R65_V3_CONFIRMATION_PROTOCOL','independent_outcome_audit':oa.get('status'),'independent_memory_audit':ma.get('status'),'per_seed':per,'failures':fail,'uncertainties':uncertain,'not_adjudicated_reasons':not_adj,'confirmation_sha256':m.get('confirmation_sha256')};Path(a.report).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
