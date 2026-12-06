#!/usr/bin/env python3
"""Aggregate-only preflight of the pinned CodRED train payload."""
import argparse, collections, hashlib, json
from pathlib import Path

EXPECTED_BYTES=9_430_185
EXPECTED_GIT_BLOB='3c52322a31255ae4bb344032b9600cf30545aa9d'

def gitblob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def sha(b): return hashlib.sha256(b).hexdigest()
def profile(rows):
    labels=collections.Counter(); pair_labels=collections.defaultdict(set); pair_docs=collections.defaultdict(set)
    docs=set(); malformed=0; same_doc=0; bad_key=0
    for row in rows:
        if not isinstance(row,list) or len(row)!=4 or not all(isinstance(x,str) and x for x in row):
            malformed+=1; continue
        key,d1,d2,label=row
        parts=key.split('#')
        if len(parts)!=2 or not all(parts): bad_key+=1
        labels[label]+=1; docs.update((d1,d2)); pair_labels[key].add(label); pair_docs[key].add((d1,d2))
        same_doc+=int(d1==d2)
    positives=sum(v for k,v in labels.items() if k.lower() not in {'n/a','na','no_relation','no relation'})
    multi=sum(len({x for x in vs if x.lower() not in {'n/a','na','no_relation','no relation'}})>1 for vs in pair_labels.values())
    return {'row_count':len(rows),'malformed_rows':malformed,'malformed_pair_keys':bad_key,'unique_entity_pair_keys':len(pair_labels),'unique_document_ids_referenced':len(docs),'same_document_pair_rows':same_doc,'positive_rows':positives,'relation_row_counts':dict(sorted(labels.items())),'pairs_with_multiple_positive_labels':int(multi),'pair_keys_with_multiple_document_pairs':sum(len(v)>1 for v in pair_docs.values())}

def main():
    p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    b=Path(a.train).read_bytes(); identity={'bytes':len(b),'git_blob_sha1':gitblob(b),'sha256':sha(b)}
    if identity['bytes']!=EXPECTED_BYTES or identity['git_blob_sha1']!=EXPECTED_GIT_BLOB: raise SystemExit('CodRED train identity mismatch before parse')
    rows=json.loads(b);agg=profile(rows)
    status='PREFLIGHT_PASS' if agg['malformed_rows']==0 and agg['malformed_pair_keys']==0 and agg['positive_rows']>0 else 'PARKED_SCHEMA_OR_SOURCE_MISMATCH'
    result={'study':'R33 CodRED train-only marker-path candidate audit','status':status,'access_boundary':{'train_parsed':True,'dev_opened':False,'test_opened':False,'raw_wikipedia_dumps_opened':False,'model_fit':False},'source':identity,'source_revision':'033c9e9d72a6fd97493aa87948e9509fd0f83e1a','aggregate_profile':agg,'interpretation':'Aggregate schema profile only; no text or source record is saved. A passing file schema does not mean sentence-level evidence annotations are released or that full document retrieval is covered.','runner_sha256':sha(Path(__file__).read_bytes())}
    Path(a.out).parent.mkdir(parents=True,exist_ok=True);Path(a.out).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({'status':status,'aggregate_profile':agg,'source':identity}))
if __name__=='__main__':main()
