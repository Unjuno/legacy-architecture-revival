#!/usr/bin/env python3
"""Independent train-only FIRE preflight replay. Does not import the runner."""
from __future__ import annotations
import argparse,collections,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];MAN=ROOT/'experiments/r31_fire/source_manifest.json'
EXAMPLE='25c6b905753b1e23bd75a0e959adea092d87590ddf9e1e6137ce176e5d69c062'
def main():
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();src=json.loads(MAN.read_text());saved=json.loads(a.archive.read_text());payload=a.data.read_bytes()
 blob=hashlib.sha1(b'blob '+str(len(payload)).encode()+b'\0'+payload).hexdigest();digest=hashlib.sha256(payload).hexdigest()
 if len(payload)!=src['train_bytes'] or blob!=src['train_git_blob_sha1'] or digest!=src['train_sha256']:raise SystemExit('pinned source integrity failure; parser not entered')
 data=json.loads(payload)
 if not isinstance(data,list):raise SystemExit('source top-level structure is not list')
 et=collections.Counter();rt=collections.Counter();pairhist=collections.Counter();sents=collections.Counter();nrel=0;npairs=0;multilabel=0;dups=0;badspan=0;badref=0;selfrel=0;readme=0;malformed_kinds=collections.Counter();empty=0;maxn=0
 for row in data:
  if not isinstance(row,dict):malformed_kinds['record_not_object']+=1;continue
  if not isinstance(row.get('tokens'),list) or not isinstance(row.get('entities'),list) or not isinstance(row.get('relations'),list):malformed_kinds['missing_or_wrong_field_type']+=1;continue
  toks=row['tokens'];ents=row['entities'];rels=row['relations'];key=hashlib.sha256(' '.join(' '.join(str(t) for t in toks).lower().split()).encode()).hexdigest();sents[key]+=1;readme+=key==EXAMPLE;empty+=len(toks)==0;maxn=max(maxn,len(ents))
  for ent in ents:
   if not isinstance(ent,dict) or not isinstance(ent.get('type'),str) or not isinstance(ent.get('start'),int) or not isinstance(ent.get('end'),int):badspan+=1;continue
   et[ent['type']]+=1
   if ent['start']<0 or ent['start']>=ent['end'] or ent['end']>len(toks):badspan+=1
  pairs=collections.defaultdict(set);seen=set()
  for rel in rels:
   nrel+=1
   if not isinstance(rel,dict) or not isinstance(rel.get('type'),str) or not isinstance(rel.get('head'),int) or not isinstance(rel.get('tail'),int):badref+=1;continue
   h,t,k=rel['head'],rel['tail'],rel['type']
   if h<0 or t<0 or h>=len(ents) or t>=len(ents):badref+=1;continue
   if h==t:selfrel+=1
   rt[k]+=1;trip=(h,t,k)
   if trip in seen:dups+=1
   seen.add(trip);pairs[(h,t)].add(k)
  multilabel+=sum(len(v)>1 for v in pairs.values());npairs+=len(pairs)
  for kinds in pairs.values():
   for kind in kinds:pairhist[kind]+=1
 candidate=sum(len(x['entities'])*(len(x['entities'])-1) for x in data if isinstance(x,dict) and isinstance(x.get('entities'),list))
 pairhist['NO_RELATION']=candidate-npairs
 repeated=sum(v-1 for v in sents.values() if v>1)
 malformed=sum(malformed_kinds.values())
 profile={'record_count':len(data),'entity_type_count':len(et),'entity_mention_count':sum(et.values()),'entity_mentions_by_type':dict(sorted(et.items())),'relation_type_count':len(rt),'relation_mentions_by_type':dict(sorted(rt.items())),'relation_mention_count':nrel,'ordered_entity_pair_candidates':candidate,'positive_ordered_pairs':npairs,'no_relation_pair_candidates':candidate-npairs,'pair_labels_including_no_relation':dict(sorted(pairhist.items())),'pairs_with_multiple_relation_types':multilabel,'duplicate_identical_relation_triples':dups,'self_relations':selfrel,'invalid_entity_spans':badspan,'invalid_relation_indices':badref,'empty_sentences':empty,'records_with_malformed_schema':malformed,'malformed_schema_kinds':dict(sorted(malformed_kinds.items())),'max_entities_in_sentence':maxn,'repeated_normalized_sentence_rows_within_train':repeated,'readme_documentation_example_fingerprint_matches':int(readme),'README_example_fingerprint_sha256':EXAMPLE}
 reasons=[]
 for key,expected in [('record_count',src['expected_train_records']),('entity_type_count',src['expected_entity_types']),('relation_type_count',src['expected_relation_types'])]:
  if profile[key]!=expected:reasons.append('unexpected_'+key)
 for key in ['invalid_entity_spans','invalid_relation_indices','records_with_malformed_schema','duplicate_identical_relation_triples','pairs_with_multiple_relation_types','self_relations']:
  if profile[key]:reasons.append(key)
 status='PASS_TRAIN_SCHEMA_PREFLIGHT' if not reasons else 'PARKED_SCHEMA_OR_SOURCE_MISMATCH'
 if profile!=saved['profile'] or status!=saved['status'] or reasons!=saved['decision_reasons']:raise SystemExit('independent profile/status mismatch')
 out={'audit':'PASS_R31_INDEPENDENT_TRAIN_PREFLIGHT_REPLAY','source_sha256':digest,'source_git_blob_sha1':blob,'record_count':len(data),'profile_matches':True,'preflight_status':status,'dev_opened':False,'test_opened':False,'verifier_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
