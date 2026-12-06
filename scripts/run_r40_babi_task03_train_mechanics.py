#!/usr/bin/env python3
"""Train-only lexical event/state mechanics screen for R40; never opens valid/test."""
from __future__ import annotations
import hashlib,json,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.babi_task03_h1_h2_h3.core import answer_story,fixture_check,parse_stories
TRAIN=ROOT/'results/babi_task03_candidate_20261205_r1/source/qa3_train.txt'
CORE=ROOT/'experiments/babi_task03_h1_h2_h3/core.py'
TRAIN_SHA='3177a5aa6de0b6a0f83a341f0929c5a0db85239cffa615dcf6fd36bd28e10258'
OUT=ROOT/'results/r40_task3_train_mechanics_20261205_r1'

def sha(b): return hashlib.sha256(b).hexdigest()
def main():
 raw=TRAIN.read_bytes()
 if sha(raw)!=TRAIN_SHA: raise SystemExit('train source hash mismatch')
 fixture=fixture_check(); stories,errors=parse_stories(raw.decode('utf-8'))
 pred=[]; event_counts=Counter(); unparsed=Counter(); support_events=0; support_total=0
 for story in stories:
  rows,events,bad=answer_story(story); pred.extend(rows)
  event_counts.update(e.kind for e in events); unparsed.update(bad)
  facts=dict(story.facts)
  for q in story.queries:
   for sid in q.support_ids:
    support_total+=1
    if sid in facts and any(e.line_id==sid for e in events): support_events+=1
 OUT.mkdir(parents=True,exist_ok=True)
 (OUT/'predictions.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in pred))
 acc=sum(r['correct'] for r in pred)/len(pred) if pred else None
 profile={'status':'TRAIN_ONLY_MECHANICS_SCREEN','train_sha256':sha(raw),'runner_sha256':sha(Path(__file__).read_bytes()),'core_sha256':sha(CORE.read_bytes()),
  'stories':len(stories),'questions':len(pred),'exact_accuracy':acc,'correct':sum(r['correct'] for r in pred),'event_counts':dict(event_counts),'unparsed_fact_count':sum(unparsed.values()),'unparsed_unique_fact_count':len(unparsed),'unparsed_fact_examples':unparsed.most_common(30),'support_fact_event_coverage':support_events/support_total if support_total else None,'support_fact_event_count':support_events,'support_fact_total':support_total,'source_format_error_count':len(errors),'source_format_errors':errors,'fixture':fixture,'scope':'train only; no learned model, validation or test access'}
 (OUT/'profile.json').write_text(json.dumps(profile,indent=2,ensure_ascii=False)+'\n')
 (OUT/'SHA256SUMS').write_text(f"{sha((OUT/'profile.json').read_bytes())}  profile.json\n{sha((OUT/'predictions.jsonl').read_bytes())}  predictions.jsonl\n")
 print(json.dumps(profile,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
