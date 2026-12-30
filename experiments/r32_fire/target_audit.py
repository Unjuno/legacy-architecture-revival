#!/usr/bin/env python3
"""R32 text-free FIRE pair/label builder; no model fitting or dev/test access."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MAN=ROOT/'experiments/r31_fire/source_manifest.json'
def sha(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def blob(b:bytes)->str:return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def norm_group(tokens)->str:
 s=' '.join(' '.join(map(str,tokens)).lower().split()).encode()
 return sha(s)
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 m=json.loads(MAN.read_text());raw=a.data.read_bytes();integrity={'bytes':len(raw),'git_blob_sha1':blob(raw),'sha256':sha(raw)}
 if integrity['bytes']!=m['train_bytes'] or integrity['git_blob_sha1']!=m['train_git_blob_sha1'] or integrity['sha256']!=m['train_sha256']:
  raise SystemExit('pinned source integrity failure; parser not entered')
 data=json.loads(raw)
 if not isinstance(data,list):raise SystemExit('expected top-level list')
 reltypes=sorted({r['type'] for row in data for r in row.get('relations',[])})
 rid={x:i for i,x in enumerate(reltypes)}
 pairs=[];group_by_row=[];counts={'rows':len(data),'entity_mentions':0,'relations':0,'ordered_pair_candidates_including_self':0,'positive_pairs':0,'multi_label_pairs':0,'self_relations':0,'duplicate_triples':0,'invalid_relations':0}
 for row_i,row in enumerate(data):
  tokens=row['tokens'];ents=row['entities'];group=norm_group(tokens);group_by_row.append(group);counts['entity_mentions']+=len(ents);counts['relations']+=len(row['relations']);counts['ordered_pair_candidates_including_self']+=len(ents)**2
  labels={};seen=set()
  for r in row['relations']:
   h,t,k=int(r['head']),int(r['tail']),r['type']
   if not (0<=h<len(ents) and 0<=t<len(ents)) or k not in rid:counts['invalid_relations']+=1;continue
   if h==t:counts['self_relations']+=1
   trip=(h,t,k)
   if trip in seen:counts['duplicate_triples']+=1
   seen.add(trip);labels.setdefault((h,t),set()).add(rid[k])
  counts['positive_pairs']+=len(labels)
  counts['multi_label_pairs']+=sum(len(v)>1 for v in labels.values())
  for h in range(len(ents)):
   for t in range(len(ents)):
    pairs.append({'row':row_i,'head':h,'tail':t,'labels':sorted(labels.get((h,t),set()))})
 # group IDs are fingerprints only; inputs and source sentence text are not serialized.
 out={'status':'PASS_R32_TARGET_AUDIT_BUILT','source':integrity,'relation_label_order':reltypes,'group_fingerprint_by_row':group_by_row,'counts':counts,'pairs':pairs,'text_saved':False,'access_boundary':{'opened_split':'train','dev_opened':False,'test_opened':False}}
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n')
 print(json.dumps({'status':out['status'],'counts':counts,'relation_types':len(reltypes),'group_count':len(set(group_by_row)),'text_saved':False}))
if __name__=='__main__':main()
