#!/usr/bin/env python3
"""Check strict replay of raw Direct-D text on the frozen H2 sample."""
from __future__ import annotations
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.verify_controlled_property_extractions import h2_sample
from scripts.generate_controlled_property_inheritance import build_world
VERIFIER=ROOT/'scripts/verify_controlled_property_predictions.py'

def run(worlds, rows, root, label):
 w=root/f'{label}_worlds.jsonl'; p=root/f'{label}_predictions.jsonl'; r=root/f'{label}_report.json'
 w.write_text(''.join(json.dumps(x)+'\n' for x in worlds)); p.write_text(''.join(json.dumps(x)+'\n' for x in rows))
 proc=subprocess.run([sys.executable,str(VERIFIER),'--worlds',str(w),'--predictions',str(p),'--report',str(r),'--expected-routes','C,D','--expected-h2-groups','11:development'],cwd=ROOT,capture_output=True,text=True)
 return proc.returncode,json.loads(r.read_text()) if r.exists() else {'errors':{'report_missing':1}}

def main():
 worlds=[build_world(11,'development',16,index) for index in range(100)]
 selected=h2_sample(11,'development',100)
 rows=[]
 for world in worlds:
  if world['world_index'] not in selected: continue
  order=world['inputs']['query_order']; qmap={a['query_id']:a['answer'] for a in world['annotations']['answers']}
  for q in (1,4,16):
   ids=order[:q]; raw='\n'.join(qmap[qid] for qid in ids)
   for route in ('C','D'):
    for qid in ids:
     row={'world_id':world['world_id'],'query_id':qid,'route':route,'cell':str(q),'answer':qmap[qid]}
     if route=='D': row['raw_teacher_output']=raw
     rows.append(row)
 with tempfile.TemporaryDirectory(prefix='h2_direct_output_replay_') as tmp:
  root=Path(tmp)
  valid_rc,valid=run(worlds,rows,root,'valid')
  altered=[dict(row) for row in rows]
  target=next(row for row in altered if row['route']=='D' and row['cell']=='4')
  group=(target['world_id'],target['cell'])
  group_rows=[row for row in altered if row['route']=='D' and (row['world_id'],row['cell'])==group]
  world=next(world for world in worlds if world['world_id']==target['world_id'])
  answer_map={row['query_id']:row['answer'] for row in group_rows}
  expected=[answer_map[qid] for qid in world['inputs']['query_order'][:4]]
  replacement=next(f'value_{i:02d}' for i in range(8) if f'value_{i:02d}' != expected[0])
  changed=[replacement,*expected[1:]]
  for row in group_rows: row['raw_teacher_output']='\n'.join(changed)
  bad_rc,bad=run(worlds,altered,root,'altered_raw')
  malformed=[dict(row) for row in rows]
  for row in malformed:
   if row['route']=='D': row['raw_teacher_output']='malformed'; row['answer']=''
  malformed_rc,malformed_report=run(worlds,malformed,root,'malformed_but_preserved')
  cases={
   'valid_direct_raw_output_replays':{'pass':valid_rc==0 and valid['status']=='PASS' and valid['direct_teacher_output_group_count']==15,'groups':valid.get('direct_teacher_output_group_count')},
   'raw_output_answer_mismatch_rejected':{'pass':bad_rc!=0 and 'direct_teacher_answer_not_replayed_from_raw' in bad.get('errors',{}),'errors':bad.get('errors')},
   'malformed_text_preserved_as_empty_answers':{'pass':malformed_rc==0 and malformed_report['status']=='PASS' and malformed_report['routes']['D']['correct']==0,'errors':malformed_report.get('errors')},
  }
 report={'status':'PASS_MECHANICS_ONLY' if all(c['pass'] for c in cases.values()) else 'FAIL_MECHANICS','scope':'generated synthetic one-seed 100-world development group; answer text is mock data for independent raw-output replay, no model result','cases':cases}
 print(json.dumps(report,indent=2,sort_keys=True))
 return 0 if report['status']=='PASS_MECHANICS_ONLY' else 2
if __name__=='__main__': raise SystemExit(main())
