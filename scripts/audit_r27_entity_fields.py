#!/usr/bin/env python3
"""Train-only aggregate audit of ZOGRASCOPE entity-linked columns; no examples archived."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,pathlib,sys,re,importlib.util
from collections import Counter

SHA='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d'
BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
FIELDS=['id','nl','mr','nl_gold_linked','nl_bracketed','entities','num_nodes','template_id','type','return_count']
MAP=re.compile(r'^([^=]+?) = (.*)$')
SLOT=re.compile(r'^(x\d+)\.([A-Za-z_][A-Za-z_0-9]*)\.([A-Za-z_][A-Za-z_0-9]*):(.*)$')

def h(b):return hashlib.sha256(b).hexdigest()
def ast_slots(ast):
 out=[]
 for m in ast['matches']:
  for n in m['nodes']:
   for lhs,v in n['where']:
    if lhs[1] is None:continue
    out.append(f"{n['var']}.{n['label']}.{lhs[1]}:{v}")
 return out

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True,type=pathlib.Path);ap.add_argument('--out',required=True,type=pathlib.Path);a=ap.parse_args()
 raw=a.input.read_bytes();blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 if h(raw)!=SHA or blob!=BLOB:raise SystemExit('SOURCE_PIN_MISMATCH')
 rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline='')))
 if len(rows)!=2905 or list(rows[0])!=FIELDS:raise SystemExit('SCHEMA_MISMATCH')
 root=pathlib.Path(__file__).resolve().parents[1]
 sys.path.insert(0,str(root/'experiments/r27_zograscope'));from cypher_ast import parse as parse_impl
 spec=importlib.util.spec_from_file_location('independent_cypher_parser',root/'scripts/verify_r27_zograscope_mechanics.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);parse_ind=mod.parse
 c=Counter(); total_slots=0; distinct_slots=0; slot_row_count=0; map_lines=0; malformed=0; map_exact_rows=0; inline_exact_rows=0; linked_headers=0; linked_header_values=0; bracket_slots=0; literal_condition_occurrences=0; duplicate_conditions=0
 for r in rows:
  ast=parse_impl(r['mr']); ast2=parse_ind(r['mr'])
  if ast!=ast2:raise SystemExit('INDEPENDENT_AST_MISMATCH')
  slots=ast_slots(ast); slots2=ast_slots(ast2)
  if Counter(slots)!=Counter(slots2):raise SystemExit('SLOT_ORACLE_MISMATCH')
  total_slots+=len(slots); literal_condition_occurrences+=sum(len(n['where']) for m in ast['matches'] for n in m['nodes'])
  duplicate_conditions+=len(slots)-len(set(slots))
  if slots:slot_row_count+=1
  em=[]
  for line in r['entities'].splitlines():
   if not line.strip():continue
   m=MAP.fullmatch(line)
   if not m:malformed+=1;continue
   key,val=m.group(1).strip(),m.group(2).strip(); q=SLOT.fullmatch(key)
   if not q:malformed+=1;continue
   em.append(key);map_lines+=1
  if Counter(set(slots))==Counter(em):map_exact_rows+=1
  bracket=re.findall(r'\[([^\[\]]+)\]',r['nl_bracketed'])
  bracket_slots+=len(bracket)
  if Counter(set(slots))==Counter(bracket):inline_exact_rows+=1
  header=[];head=True
  for line in r['nl_gold_linked'].splitlines():
   m=re.fullmatch(r'\[([^\]]+)\] = (.*)',line) if head else None
   if m:header.append((m.group(1),m.group(2)))
   else:head=False
  linked_headers+=len(header);linked_header_values+=sum(bool(v) for _,v in header)
  if not r['entities']:c['empty_entities_rows']+=1
  if not r['nl_gold_linked']:c['empty_nl_gold_linked_rows']+=1
  if not r['nl_bracketed']:c['empty_nl_bracketed_rows']+=1
 out={'status':'TRAIN_ONLY_ENTITY_FIELD_AUDIT','source':{'sha256':h(raw),'git_blob':blob,'bytes':len(raw)},'rows':len(rows),'independent_ast_parsers_agree_all_rows':True,'summary':{'rows_with_condition_slots':slot_row_count,'literal_condition_occurrences':literal_condition_occurrences,'distinct_condition_slots':total_slots-duplicate_conditions,'repeated_condition_occurrences':duplicate_conditions,'entity_map_lines':map_lines,'malformed_entity_map_lines':malformed,'entity_map_exact_distinct_slot_rows':map_exact_rows,'inline_bracket_slot_count':bracket_slots,'nl_bracketed_exact_distinct_slot_rows':inline_exact_rows,'nl_gold_linked_prefix_mapping_lines':linked_headers,'empty_entities_rows':c['empty_entities_rows'],'empty_nl_gold_linked_rows':c['empty_nl_gold_linked_rows'],'empty_nl_bracketed_rows':c['empty_nl_bracketed_rows']},'access_boundary':{'train_only':True,'official_evaluation_members_accessed':False,'graph_dump_accessed':False,'raw_examples_archived':False}}
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
