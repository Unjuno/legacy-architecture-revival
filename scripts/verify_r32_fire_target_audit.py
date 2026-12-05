#!/usr/bin/env python3
"""Independent R32 target reconstruction; does not import experiment runner."""
from __future__ import annotations
import argparse,hashlib,json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];MAN=ROOT/'experiments/r31_fire/source_manifest.json'
def digest(b):return hashlib.sha256(b).hexdigest()
def git_blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 m=json.loads(MAN.read_text());raw=a.data.read_bytes();got={'bytes':len(raw),'git_blob_sha1':git_blob(raw),'sha256':digest(raw)}
 if got!={'bytes':m['train_bytes'],'git_blob_sha1':m['train_git_blob_sha1'],'sha256':m['train_sha256']}:raise SystemExit('source integrity mismatch; no parser entered')
 rows=json.loads(raw);saved=json.loads(a.archive.read_text());types=sorted(set(rel['type'] for row in rows for rel in row['relations']));idx={t:i for i,t in enumerate(types)};pairs=[];groups=[]
 ct=Counter({'rows':len(rows),'entity_mentions':0,'relations':0,'ordered_pair_candidates_including_self':0,'positive_pairs':0,'multi_label_pairs':0,'self_relations':0,'duplicate_triples':0,'invalid_relations':0})
 for ri,row in enumerate(rows):
  tokens=row['tokens'];entities=row['entities'];group=digest(' '.join(' '.join(str(x) for x in tokens).lower().split()).encode());groups.append(group);ct['entity_mentions']+=len(entities);ct['relations']+=len(row['relations']);ct['ordered_pair_candidates_including_self']+=len(entities)*len(entities)
  ys={};seen=set()
  for rel in row['relations']:
   h=rel['head'];t=rel['tail'];label=rel['type']
   if not isinstance(h,int) or not isinstance(t,int) or h<0 or t<0 or h>=len(entities) or t>=len(entities) or label not in idx:ct['invalid_relations']+=1;continue
   if h==t:ct['self_relations']+=1
   key=(h,t,label)
   if key in seen:ct['duplicate_triples']+=1
   seen.add(key);ys.setdefault((h,t),set()).add(idx[label])
  ct['positive_pairs']+=len(ys);ct['multi_label_pairs']+=sum(len(v)>1 for v in ys.values())
  for h in range(len(entities)):
   for t in range(len(entities)):
    pairs.append({'row':ri,'head':h,'tail':t,'labels':sorted(ys.get((h,t),set()))})
 if saved.get('source')!=got or saved.get('relation_label_order')!=types or saved.get('group_fingerprint_by_row')!=groups or saved.get('counts')!=dict(ct) or saved.get('pairs')!=pairs:raise SystemExit('independent reconstruction differs from archived target table')
 audit={'status':'PASS_R32_INDEPENDENT_TARGET_REPLAY','source':got,'rows':len(rows),'relation_types':len(types),'pair_rows':len(pairs),'group_count':len(set(groups)),'pair_targets_match':True,'group_fingerprints_match':True,'text_saved':False,'dev_opened':False,'test_opened':False,'verifier_sha256':digest(Path(__file__).read_bytes())}
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(audit,indent=2,sort_keys=True)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
