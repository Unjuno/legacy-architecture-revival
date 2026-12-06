#!/usr/bin/env python3
"""Read only QUITE Metadata.csv and summarize original-network split overlap."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,urllib.request
from collections import Counter,defaultdict
from pathlib import Path

COMMIT='2d5197b867452da937ab9cd44091ec962da8a0b4'
URL=f'https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{COMMIT}/data/quite-corpus/Metadata.csv'
EXPECTED_GIT_BLOB='0d568d0e7d92151994e374c2ffc55a6e6d3de55d'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=Path('results/quite_candidate_audit_20261205_r1/profile.json'));a=ap.parse_args()
    req=urllib.request.Request(URL,headers={'User-Agent':'legacy-architecture-revival-research-audit'})
    with urllib.request.urlopen(req,timeout=30) as response: raw=response.read()
    blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    if blob!=EXPECTED_GIT_BLOB:raise RuntimeError(f'pinned metadata blob mismatch: {blob}')
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8'))))
    required={'filename','network_name','split'}
    if not rows or not required.issubset(rows[0]):raise RuntimeError('unexpected metadata schema')
    splits=Counter();groups=defaultdict(set);subnet_counts=defaultdict(Counter)
    for row in rows:
        name=row['network_name'].strip();split=row['split'].strip().casefold()
        if not name or split not in {'train','validation','test'}:raise RuntimeError('invalid metadata row')
        splits[split]+=1;groups[name].add(split);subnet_counts[name][split]+=1
    overlap={k:sorted(v) for k,v in sorted(groups.items()) if len(v)>1}
    report={'status':'GROUP_SPLIT_OVERLAP_FOUND' if overlap else 'GROUP_SPLIT_DISJOINT',
      'source':'official QUITE repository Metadata.csv','source_commit':COMMIT,'source_url':URL,
      'subnetwork_rows':len(rows),'subnetwork_rows_by_split':dict(sorted(splits.items())),
      'unique_source_networks':len(groups),'source_networks_by_split_membership_count':dict(sorted(Counter(str(len(v)) for v in groups.values()).items())),
      'source_network_split_memberships':{k:sorted(v) for k,v in sorted(groups.items())},
      'source_network_subnetwork_counts':{k:dict(sorted(v.items())) for k,v in sorted(subnet_counts.items())},
      'overlapping_source_networks':overlap,'metadata_git_blob_sha1':blob,'metadata_sha256':hashlib.sha256(raw).hexdigest(),
      'example_payload_requested':False,'problog_payload_requested':False,'answers_or_queries_requested':False,
      'dev_or_test_example_payload_requested':False,'text_or_example_ids_saved':False,
      'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
