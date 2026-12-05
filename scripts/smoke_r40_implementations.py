#!/usr/bin/env python3
"""Project-authored synthetic smoke fixtures only; never reads benchmark splits."""
from __future__ import annotations
import json,pickle,sys,argparse,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.babi_task03_h1_h2_h3.core import Event,parse_runtime_query
from experiments.babi_task03_h1_h2_h3.models import DirectAnswerMLP,query_input
from experiments.babi_task03_h1_h2_h3.representations import EventStudent

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=ROOT/'results/r40_implementation_smoke_20261205_r1');args=ap.parse_args()
 examples=[
  ('Mina picked up the apple.',Event('pickup','mina',item='apple')),
  ('Noah got the ball there.',Event('pickup','noah',item='ball',location='there')),
  ('Mina went to the kitchen.',Event('move','mina',location='kitchen')),
  ('Noah moved back to the office.',Event('move','noah',location='office')),
  ('Mina put down the apple there.',Event('drop','mina',item='apple',location='there')),
  ('Noah discarded the ball.',Event('drop','noah',item='ball')),
 ]
 x=[s for s,_ in examples];y=[e for _,e in examples]
 s1=EventStudent(4101).fit(x,y);s2=EventStudent(4102).fit(x,y)
 for model in (s1,s2):
  for text,gold in examples:
   pred=model.parse(text,1)
   if (pred.kind,pred.actor,pred.item,pred.location)!=(gold.kind,gold.actor,gold.item,gold.location):raise SystemExit(f'event student fixture mismatch: {text}: {pred} != {gold}')
 q=parse_runtime_query('Where was the apple before the kitchen?',4)
 if q is None or q.item!='apple' or q.destination!='kitchen' or q.support_ids or q.answer:raise SystemExit('runtime query input guard failed')
 facts=[(1,'Mina picked up the apple.'),(2,'Mina went to the hall.'),(5,'Mina went to the garden.')]
 inp=query_input(facts,q.question,q.line_id)
 if 'garden' in inp or 'support' in inp.casefold():raise SystemExit('direct model input contains a future fact or support annotation')
 inputs=[f'Facts: Mina moved to the {room}. Question: Where was the apple before the kitchen?' for room in ('hall','office','garden','bathroom','hallway','bedroom')]
 labels=['hall','office','garden','bathroom','hallway','bedroom']
 f=DirectAnswerMLP(4101).fit(inputs,labels);g=DirectAnswerMLP(4102).fit(inputs,labels)
 for model in (f,g):
  blob=model.serialized_bytes();reloaded=pickle.loads(blob)
  if reloaded.predict(inputs[0]) not in labels:raise SystemExit('direct MLP serialization/prediction failed')
 report={'status':'PASS_SYNTHETIC_IMPLEMENTATION_SMOKE','scope':'project-authored fixtures only; benchmark train/valid/test not opened; no performance claim','event_student_seeds':[4101,4102],'event_fixture_count':len(examples),'direct_mlp_fit_predict_serialization':'PASS','runtime_question_support_isolation':'PASS','future_fact_exclusion':'PASS','fit_diagnostics':{'event_student_seed_4101':s1.fit_diagnostics,'event_student_seed_4102':s2.fit_diagnostics,'direct_mlp_seed_4101':f.fit_diagnostics,'direct_mlp_seed_4102':g.fit_diagnostics},'smoke_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 if args.out.exists():raise SystemExit(f'preserve existing smoke archive; choose a new path: {args.out}')
 args.out.mkdir(parents=True)
 (args.out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
 (args.out/'SHA256SUMS').write_text(f"{hashlib.sha256((args.out/'report.json').read_bytes()).hexdigest()}  report.json\n")
 (args.out/'README.md').write_text('# R40 synthetic implementation smoke\n\n**PASS_SYNTHETIC_IMPLEMENTATION_SMOKE.** Project-authored examples only; no bAbI train/validation/test split was opened. This verifies event-student fit/parse on seen fixtures, direct-MLP fit/predict/serialization, query support isolation and future-fact exclusion. It is not task performance or H1/H2/H3 evidence. Captured optimizer warnings and convergence counts are preserved in `report.json`.\n\nReproduce from the repository root with `python scripts/smoke_r40_implementations.py`; verify with `sha256sum -c SHA256SUMS` from this directory.\n')
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()
