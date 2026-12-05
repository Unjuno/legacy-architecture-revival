#!/usr/bin/env python3
"""Freeze train-only R27 slot-annotated folds; saves row IDs only, never text."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,pathlib,sys
from collections import defaultdict

SHA='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d'
BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
SENTINEL='<R27_VALUE_SLOT>'
def h(b):return hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True,type=pathlib.Path);ap.add_argument('--out',required=True,type=pathlib.Path);a=ap.parse_args()
 raw=a.input.read_bytes();blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 if h(raw)!=SHA or blob!=BLOB:raise SystemExit('SOURCE_PIN_MISMATCH')
 rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline='')))
 if len(rows)!=2905:raise SystemExit('SOURCE_ROW_COUNT_MISMATCH')
 sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'experiments/r27_zograscope'));from cypher_ast import parse
 sk=[]
 for r in rows:
  ast=parse(r['mr'])
  for m in ast['matches']:
   for n in m['nodes']:
    for c in n['where']:c[1]=SENTINEL
  sk.append(json.dumps(ast,sort_keys=True,separators=(',',':'),ensure_ascii=False))
 by_label=defaultdict(lambda:defaultdict(list));by_input=defaultdict(list)
 for i,r in enumerate(rows):by_label[sk[i]][r['mr']].append(i);by_input[r['nl_bracketed']].append(i)
 allfold=[]
 for seed in (17,23,29):
  val=set()
  for label,qs in by_label.items():
   if len(qs)>=2:
    q=min(qs,key=lambda x:hashlib.sha256(f'{seed}\0{x}'.encode()).hexdigest())
    val.update(qs[q])
  # Close validation over exact repeated slot-annotated inputs.
  for group in by_input.values():
   if any(i in val for i in group):val.update(group)
  # If a group move removes all train support for a class, move all of its examples back to train.
  while True:
   unsupported=[label for label in by_label if any(i in val for q in by_label[label].values() for i in q) and not any(i not in val for q in by_label[label].values() for i in q)]
   if not unsupported:break
   to_train=set(i for label in unsupported for q in by_label[label].values() for i in q)
   # Group closure: any repeated input group touched by to_train moves completely to train.
   for group in by_input.values():
    if any(i in to_train for i in group):to_train.update(group)
   before=len(val);val.difference_update(to_train)
   if len(val)==before:raise SystemExit('FOLD_CLOSURE_STALLED')
  train=set(range(len(rows)))-val
  elig={label for label,qs in by_label.items() if len(qs)>=2}
  scored={sk[i] for i in val}
  rec={'seed':seed,'train_row_ids':[rows[i]['id'] for i in sorted(train)],'validation_row_ids':[rows[i]['id'] for i in sorted(val)],'eligible_labels':len(elig),'scored_labels':len(scored),'eligible_class_train_rows':sum(1 for i in train if sk[i] in elig),'train_only_class_rows':sum(1 for i in train if sk[i] not in elig),'train_rows':len(train),'validation_rows':len(val),'train_ids_sha256':h('\n'.join(rows[i]['id'] for i in sorted(train)).encode()),'validation_ids_sha256':h('\n'.join(rows[i]['id'] for i in sorted(val)).encode())}
  allfold.append(rec)
 out={'status':'FROZEN_TRAIN_ONLY_SLOT_FOLDS','source':{'sha256':h(raw),'git_blob':blob,'bytes':len(raw)},'input_column':'nl_bracketed','target':'value-stripped full AST skeleton','seeds':allfold,'access_boundary':{'official_evaluation_members_accessed':False,'graph_dump_accessed':False,'raw_text_archived':False}}
 a.out.parent.mkdir(parents=True,exist_ok=True)
 if a.out.exists():raise SystemExit('REFUSE_OVERWRITE')
 a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({**out,'seeds':[{k:v for k,v in x.items() if k not in ('train_row_ids','validation_row_ids')} for x in allfold]},indent=2))
if __name__=='__main__':main()
