#!/usr/bin/env python3
"""R31 FIRE train-only schema/provenance audit; emits no example text."""
from __future__ import annotations
import argparse, collections, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
MAN=ROOT/'experiments/r31_fire/source_manifest.json'
README_EXAMPLE_SHA='25c6b905753b1e23bd75a0e959adea092d87590ddf9e1e6137ce176e5d69c062'
def sha(b: bytes)->str:return hashlib.sha256(b).hexdigest()
def gitblob(b: bytes)->str:return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def norm_sha(tokens)->str:return sha(' '.join(' '.join(map(str,tokens)).lower().split()).encode())
def summarize(records):
 entity_types=collections.Counter();relation_types=collections.Counter();pair_labels=collections.Counter();sentence_hashes=collections.Counter()
 malformed=[];bad_spans=0;bad_indices=0;self_relations=0;duplicate_triples=0;multi_label_pairs=0;readme_matches=0;candidate_pairs=0;positive_pairs=0;positive_mentions=0;empty_sentence=0;max_entities=0
 for ri,row in enumerate(records):
  if not isinstance(row,dict):malformed.append('record_not_object');continue
  tokens=row.get('tokens');entities=row.get('entities');relations=row.get('relations')
  if not isinstance(tokens,list) or not isinstance(entities,list) or not isinstance(relations,list):malformed.append('missing_or_wrong_field_type');continue
  if not tokens:empty_sentence+=1
  sentence_hashes[norm_sha(tokens)]+=1
  readme_matches+=int(norm_sha(tokens)==README_EXAMPLE_SHA)
  max_entities=max(max_entities,len(entities));entity_ok=True
  for e in entities:
   if not isinstance(e,dict) or not isinstance(e.get('type'),str) or not isinstance(e.get('start'),int) or not isinstance(e.get('end'),int):bad_spans+=1;entity_ok=False;continue
   entity_types[e['type']]+=1
   if not (0<=e['start']<e['end']<=len(tokens)):bad_spans+=1;entity_ok=False
  pair_to_labels=collections.defaultdict(set);seen=set()
  for rel in relations:
   positive_mentions+=1
   if not isinstance(rel,dict) or not isinstance(rel.get('type'),str) or not isinstance(rel.get('head'),int) or not isinstance(rel.get('tail'),int):bad_indices+=1;continue
   relation_types[rel['type']]+=1;h=rel['head'];t=rel['tail']
   if h<0 or t<0 or h>=len(entities) or t>=len(entities):bad_indices+=1;continue
   if h==t:self_relations+=1
   key=(h,t,rel['type'])
   if key in seen:duplicate_triples+=1
   seen.add(key);pair_to_labels[(h,t)].add(rel['type'])
  multi_label_pairs+=sum(len(v)>1 for v in pair_to_labels.values())
  positive_pairs+=len(pair_to_labels)
  candidate_pairs+=len(entities)*max(0,len(entities)-1)
  for (h,t),labels in pair_to_labels.items():
   for label in labels:pair_labels[label]+=1
  # Preserve only hashes/counts; no text or tokens are serialized.
 duplicates=sum(n-1 for n in sentence_hashes.values() if n>1)
 pair_labels['NO_RELATION']=candidate_pairs-positive_pairs
 return {'record_count':len(records),'entity_type_count':len(entity_types),'entity_mention_count':sum(entity_types.values()),'entity_mentions_by_type':dict(sorted(entity_types.items())),'relation_type_count':len(relation_types),'relation_mentions_by_type':dict(sorted(relation_types.items())),'relation_mention_count':positive_mentions,'ordered_entity_pair_candidates':candidate_pairs,'positive_ordered_pairs':positive_pairs,'no_relation_pair_candidates':candidate_pairs-positive_pairs,'pair_labels_including_no_relation':dict(sorted(pair_labels.items())),'pairs_with_multiple_relation_types':multi_label_pairs,'duplicate_identical_relation_triples':duplicate_triples,'self_relations':self_relations,'invalid_entity_spans':bad_spans,'invalid_relation_indices':bad_indices,'empty_sentences':empty_sentence,'records_with_malformed_schema':len(malformed),'malformed_schema_kinds':dict(sorted(collections.Counter(malformed).items())),'max_entities_in_sentence':max_entities,'repeated_normalized_sentence_rows_within_train':duplicates,'readme_documentation_example_fingerprint_matches':readme_matches,'README_example_fingerprint_sha256':README_EXAMPLE_SHA}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();src=json.loads(MAN.read_text());raw=a.data.read_bytes()
 integrity={'bytes':len(raw),'git_blob_sha1':gitblob(raw),'sha256':sha(raw)}
 if integrity['bytes']!=src['train_bytes'] or integrity['git_blob_sha1']!=src['train_git_blob_sha1'] or src['train_sha256'] is None or integrity['sha256']!=src['train_sha256']:
  raise SystemExit('source bytes do not match finalized pinned manifest; no JSON parsing performed')
 records=json.loads(raw)
 if not isinstance(records,list):raise SystemExit('schema mismatch: expected a top-level list; preserve this failure and do not adapt under this registration')
 counts=summarize(records)
 reasons=[]
 if counts['record_count']!=src['expected_train_records']:reasons.append('unexpected_record_count')
 if counts['entity_type_count']!=src['expected_entity_types']:reasons.append('unexpected_entity_type_count')
 if counts['relation_type_count']!=src['expected_relation_types']:reasons.append('unexpected_relation_type_count')
 for k in ['invalid_entity_spans','invalid_relation_indices','records_with_malformed_schema','duplicate_identical_relation_triples','pairs_with_multiple_relation_types','self_relations']:
  if counts[k]:reasons.append(k)
 status='PASS_TRAIN_SCHEMA_PREFLIGHT' if not reasons else 'PARKED_SCHEMA_OR_SOURCE_MISMATCH'
 out={'status':status,'decision_reasons':reasons,'access_boundary':{'opened_split':'train','dev_opened':False,'test_opened':False,'record_text_saved':False},'source':integrity,'manifest_sha256':sha(MAN.read_bytes()),'runner_sha256':sha(Path(__file__).read_bytes()),'profile':counts}
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'status':status,'decision_reasons':reasons,'record_count':counts['record_count'],'entity_types':counts['entity_type_count'],'relation_types':counts['relation_type_count'],'multi_label_pairs':counts['pairs_with_multiple_relation_types'],'readme_example_matches':counts['readme_documentation_example_fingerprint_matches']}))
 if reasons:raise SystemExit(2)
if __name__=='__main__':main()
