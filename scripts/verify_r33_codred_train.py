#!/usr/bin/env python3
"""Independent aggregate-only CodRED train preflight replay."""
import argparse,collections,hashlib,json
from pathlib import Path
N=9430185; BLOB='3c52322a31255ae4bb344032b9600cf30545aa9d'
NA={'n/a','na','no_relation','no relation'}
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def replay(data):
 counts={};pairs={};docsets={};docs=set();malformed=badkey=samedoc=0
 for row in data:
  if not isinstance(row,list) or len(row)!=4 or any(not isinstance(x,str) or not x for x in row):malformed+=1;continue
  key,left,right,rel=row;parts=key.split('#')
  if len(parts)!=2 or not parts[0] or not parts[1]:badkey+=1
  counts[rel]=counts.get(rel,0)+1;docs.update((left,right));pairs.setdefault(key,set()).add(rel);docsets.setdefault(key,set()).add((left,right));samedoc+=left==right
 positive=sum(n for r,n in counts.items() if r.lower() not in NA)
 multi=sum(len({r for r in rels if r.lower() not in NA})>1 for rels in pairs.values())
 return {'row_count':len(data),'malformed_rows':malformed,'malformed_pair_keys':badkey,'unique_entity_pair_keys':len(pairs),'unique_document_ids_referenced':len(docs),'same_document_pair_rows':samedoc,'positive_rows':positive,'relation_row_counts':dict(sorted(counts.items())),'pairs_with_multiple_positive_labels':multi,'pair_keys_with_multiple_document_pairs':sum(len(v)>1 for v in docsets.values())}
def main():
 p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--result',required=True);p.add_argument('--out',required=True);a=p.parse_args();raw=Path(a.train).read_bytes();ident={'bytes':len(raw),'git_blob_sha1':blob(raw),'sha256':sha(raw)}
 if ident['bytes']!=N or ident['git_blob_sha1']!=BLOB:raise SystemExit('pinned train file mismatch')
 r=json.loads(Path(a.result).read_text());again=replay(json.loads(raw))
 if ident!=r['source'] or again!=r['aggregate_profile']:raise SystemExit('independent aggregate replay mismatch')
 status='PREFLIGHT_PASS' if again['malformed_rows']==0 and again['malformed_pair_keys']==0 and again['positive_rows']>0 else 'PARKED_SCHEMA_OR_SOURCE_MISMATCH'
 if status!=r['status']:raise SystemExit('preflight decision mismatch')
 out={'audit':'PASS_R33_INDEPENDENT_TRAIN_PROFILE_REPLAY','source':ident,'aggregate_profile_matches':True,'decision_matches':True,'dev_opened':False,'test_opened':False,'raw_wikipedia_dumps_opened':False,'verifier_sha256':sha(Path(__file__).read_bytes())}
 Path(a.out).parent.mkdir(parents=True,exist_ok=True);Path(a.out).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
