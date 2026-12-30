#!/usr/bin/env python3
"""Independent standard-library audit of R40 A+Q train predictions."""
from __future__ import annotations
import argparse,hashlib,json,re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TRAIN=ROOT/'results/babi_task03_candidate_20261205_r1/source/qa3_train.txt'
PRED=ROOT/'results/r40_task3_train_mechanics_20261205_r1/predictions.jsonl'
TRAIN_SHA='3177a5aa6de0b6a0f83a341f0929c5a0db85239cffa615dcf6fd36bd28e10258'

# Deliberately independent grammar/AST-free parser; no imports from core.py.
def digest(b):return hashlib.sha256(b).hexdigest()
def entity(s):
 s=re.sub(r'\s+',' ',s.strip().rstrip('.,?!')).casefold()
 for article in ('the ','a ','an '):
  if s.startswith(article): return s[len(article):]
 return s

def event(sentence,line_id):
 s=sentence.strip()
 patterns=[
  ('pickup',r'^(.+?) (?:picked up|picked|grabbed|got|took) (?:(?:the|a|an) )?(.+?)\.$'),
  ('move',r'^(.+?) (?:went|travelled|traveled|journeyed|moved) (?:back )?to (?:(?:the|a|an) )?(.+?)\.$'),
  ('drop',r'^(.+?) (?:put down) (?:(?:the|a|an) )?(.+?)\.$'),
  ('drop',r'^(.+?) (?:dropped|left|discarded) (?:(?:the|a|an) )?(.+?)\.$'),
 ]
 for kind,pattern in patterns:
  m=re.fullmatch(pattern,s,re.I)
  if not m: continue
  who=entity(m.group(1)); arg=m.group(2).strip(); here=arg.casefold().endswith(' there')
  if here: arg=arg[:-6].rstrip()
  arg=entity(arg)
  if kind=='move': return {'kind':kind,'actor':who,'destination':arg,'line':line_id}
  if kind=='pickup': return {'kind':kind,'actor':who,'item':arg,'line':line_id}
  return {'kind':kind,'actor':who,'item':arg,'here':here,'line':line_id}
 return None

def scan(text):
 stories=[]; cur=None; sid=-1; errors=[]
 for n,line in enumerate(text.splitlines(),1):
  if not line.strip(): continue
  m=re.match(r'^(\d+) (.*)$',line)
  if not m: errors.append(n); continue
  no=int(m.group(1)); body=m.group(2)
  if no==1:
   if cur is not None:stories.append(cur)
   sid+=1;cur={'id':sid,'facts':[],'queries':[]}
  if cur is None:errors.append(n);continue
  cols=body.split('\t')
  if len(cols)==1:cur['facts'].append((no,cols[0].strip()))
  elif len(cols)==3:
   q=re.fullmatch(r'^Where was (?:(?:the|a|an) )?(.+?) before (?:(?:the|a|an) )?(.+?)\?$',cols[0].strip(),re.I)
   try: refs=[int(x) for x in cols[2].split()]
   except ValueError:refs=[]
   if not q or not refs:errors.append(n);continue
   cur['queries'].append({'line':no,'item':entity(q.group(1)),'destination':entity(q.group(2)),'question':cols[0].strip(),'gold':entity(cols[1]),'refs':refs})
  else:errors.append(n)
 if cur is not None:stories.append(cur)
 return stories,errors

def answer(events,item,destination,cutoff):
 where={};carrying={};previous=None
 for e in sorted((x for x in events if x['line']<cutoff),key=lambda z:z['line']):
  if e['kind']=='pickup':
   carrying[e['item']]=e['actor']
   if e['actor'] in where:where[e['item']]=where[e['actor']]
  elif e['kind']=='move':
   who=e['actor'];old=where.get(who);new=e['destination']
   if old is None:where[who]=new;continue
   for obj,holder in carrying.items():
    if holder==who:
     if obj==item and new==destination:previous=old
     where[obj]=new
   where[who]=new
  else:
   obj=e['item'];holder=e['actor']
   if holder in where:where[obj]=where[holder]
   carrying.pop(obj,None)
 return previous

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=ROOT/'results/r40_task3_train_mechanics_20261205_r1/independent_audit.json');a=ap.parse_args()
 raw=TRAIN.read_bytes()
 if digest(raw)!=TRAIN_SHA:raise SystemExit('train source hash mismatch')
 stories,errors=scan(raw.decode('utf-8'));saved=[json.loads(s) for s in PRED.read_text().splitlines() if s.strip()]
 generated=[];event_counts=Counter();unparsed=[]
 for st in stories:
  es=[]
  for no,sentence in st['facts']:
   e=event(sentence,no)
   if e is None:unparsed.append((st['id'],no))
   else:es.append(e);event_counts[e['kind']]+=1
  for q in st['queries']:
   p=answer(es,q['item'],q['destination'],q['line'])
   generated.append({'story_id':st['id'],'line_id':q['line'],'question':q['question'],'gold':q['gold'],'predicted':p,'correct':p==q['gold'],'support_ids':q['refs']})
 mismatches=[i for i,(x,y) in enumerate(zip(saved,generated)) if x!=y]
 report={'audit':'PASS' if not (errors or unparsed or mismatches or len(saved)!=len(generated)) else 'FAIL','train_sha256':digest(raw),'stories':len(stories),'questions':len(generated),'saved_predictions':len(saved),'source_parse_errors':len(errors),'unparsed_fact_count':len(unparsed),'independent_event_counts':dict(event_counts),'prediction_mismatches':len(mismatches),'accuracy':sum(x['correct'] for x in generated)/len(generated),'correct':sum(x['correct'] for x in generated),'method_runner_sha256':digest((ROOT/'scripts/run_r40_babi_task03_train_mechanics.py').read_bytes()),'independent_verifier_sha256':digest(Path(__file__).read_bytes()),'profile_sha256':digest((PRED.parent/'profile.json').read_bytes()),'prediction_file_sha256':digest(PRED.read_bytes()),'validation_or_test_accessed':False}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
 if report['audit']!='PASS':raise SystemExit(2)
if __name__=='__main__':main()
