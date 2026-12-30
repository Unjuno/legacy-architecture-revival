#!/usr/bin/env python3
"""Train-only B parser coverage and canonical event parity audit; never opens valid/test."""
from __future__ import annotations
import hashlib,json,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.babi_task03_h1_h2_h3.core import lexical_event,parse_stories
from experiments.babi_task03_h1_h2_h3.representations import SpacyEventParser
TRAIN=ROOT/'results/babi_task03_candidate_20261205_r1/source/qa3_train.txt'
TRAIN_SHA='3177a5aa6de0b6a0f83a341f0929c5a0db85239cffa615dcf6fd36bd28e10258'
OUT=ROOT/'results/r40_spacy_train_representation_20261205_r1'
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(e):
 if e is None:return None
 return {'kind':e.kind,'actor':e.actor,'item':e.item,'location':e.location,'line_id':e.line_id}
def main():
 raw=TRAIN.read_bytes()
 if sha(raw)!=TRAIN_SHA:raise SystemExit('train source hash mismatch')
 stories,errors=parse_stories(raw.decode())
 parser=SpacyEventParser(); rows=[]; miss=[]; mismatches=[]; kinds=Counter()
 for story in stories:
  for line,text in story.facts:
   a=lexical_event(text,line);b=parser.parse(text,line)
   kinds[a.kind if a else 'A_none']+=1
   if b is None:miss.append({'story_id':story.story_id,'line_id':line,'text':text})
   ca,cb=canon(a),canon(b)
   if ca!=cb:mismatches.append({'story_id':story.story_id,'line_id':line,'text':text,'A':ca,'B':cb})
   rows.append({'story_id':story.story_id,'line_id':line,'text':text,'A':ca,'B':cb})
 OUT.mkdir(parents=True,exist_ok=True)
 (OUT/'event_tuples.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
 report={'status':'TRAIN_ONLY_PARSER_PARITY_PASS' if not(errors or miss or mismatches) else 'TRAIN_ONLY_PARSER_PARITY_FAIL','train_sha256':sha(raw),'stories':len(stories),'fact_sentences':len(rows),'source_parse_errors':len(errors),'A_event_counts':dict(kinds),'B_unparsed':len(miss),'A_B_tuple_mismatches':len(mismatches),'miss_examples':miss[:20],'mismatch_examples':mismatches[:20],'parser_sha256':sha((ROOT/'experiments/babi_task03_h1_h2_h3/representations.py').read_bytes()),'core_sha256':sha((ROOT/'experiments/babi_task03_h1_h2_h3/core.py').read_bytes()),'audit_runner_sha256':sha(Path(__file__).read_bytes()),'model_wheel_sha256':'1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85','model_artifact_sha256':'14a2f31bc476af87019819ea8c9948fabdfd473a442edd6b1cba62bf0c2c0f55','scope':'train-only parser coverage/parity; no fitting, validation/test, H1 decision or runtime comparison'}
 (OUT/'profile.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
 (OUT/'SHA256SUMS').write_text(''.join(f"{sha((OUT/f).read_bytes())}  {f}\n" for f in ['profile.json','event_tuples.jsonl']))
 print(json.dumps(report,indent=2,ensure_ascii=False))
 if report['status']!='TRAIN_ONLY_PARSER_PARITY_PASS':raise SystemExit(2)
if __name__=='__main__':main()
