#!/usr/bin/env python3
"""Audit route-isolated R65 worker memory measurements and coverage."""
import argparse,json
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--measurements',required=True);p.add_argument('--report',required=True);a=p.parse_args();rows=[json.loads(x) for x in Path(a.measurements).read_text().splitlines() if x.strip()];errors=[];expected={(s,r) for s in (41,53,67) for r in ('teacher','student')};got={(int(x['seed']),x['route']) for x in rows}
 if got!=expected:errors.append('seed_route_coverage')
 for x in rows:
  if x['clusters']!=4800 or x['queries']!=38400 or x['batch_size']!=1 or not x['streaming_input'] or not x['disk_and_process_startup_included_in_peak_rss']:errors.append(f'protocol_fields:{x["seed"]}:{x["route"]}')
  if int(x['peak_rss_kib'])<=0:errors.append(f'invalid_rss:{x["seed"]}:{x["route"]}')
 for s in (41,53,67):
  m={x['route']:int(x['peak_rss_kib']) for x in rows if int(x['seed'])==s}
  if len(m)==2 and m['student']>m['teacher']:errors.append(f'student_memory_exceeds_teacher:{s}')
 out={'status':'PASS' if not errors else 'FAIL','errors':len(errors),'first_errors':errors[:50],'measurement_rows':len(rows),'student_peak_rss_le_teacher_each_seed':not any('student_memory_exceeds_teacher' in x for x in errors)};Path(a.report).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True));
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
