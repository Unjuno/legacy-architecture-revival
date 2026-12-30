#!/usr/bin/env python3
"""R52 aggregate-only numeric answer range bins on R51-approved QUITE train groups."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,math,platform,sys,urllib.request
from collections import Counter,defaultdict
from pathlib import Path

COMMIT="2d5197b867452da937ab9cd44091ec962da8a0b4"
ROOT=f"https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{COMMIT}/data/quite-corpus"
META_URL=f"{ROOT}/Metadata.csv"; META_BLOB="0d568d0e7d92151994e374c2ffc55a6e6d3de55d"
FIT={"ALARM","ASIA","CHILD","HAILFINDER","INSURANCE","MUNIN"}
VAL={"SACHS","WATER"}; ALLOWED=FIT|VAL
BINS=("lt_0","eq_0","0_to_1","eq_1","1_to_10","10_to_100","gt_100","non_numeric_or_nonfinite")

def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"legacy-architecture-revival-r52-audit"})
    with urllib.request.urlopen(req,timeout=45) as r:
        if r.status!=200: raise RuntimeError(f"HTTP {r.status}")
        return r.read()

def bucket(x):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x): return BINS[-1]
    if x<0:return BINS[0]
    if x==0:return BINS[1]
    if x<1:return BINS[2]
    if x==1:return BINS[3]
    if x<=10:return BINS[4]
    if x<=100:return BINS[5]
    return BINS[6]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    meta=get(META_URL); blob=hashlib.sha1(b"blob "+str(len(meta)).encode()+b"\0"+meta).hexdigest()
    if blob!=META_BLOB:raise RuntimeError(f"metadata blob mismatch: {blob}")
    rows=list(csv.DictReader(io.StringIO(meta.decode())))
    selected=[(r['network_name'].strip(),r['filename'].strip()) for r in rows if r['split'].strip().casefold()=='train' and r['network_name'].strip() in ALLOWED]
    if {g for g,_ in selected}!=ALLOWED:raise RuntimeError("frozen group allowlist not present")
    group_bins=defaultdict(Counter); group_files=Counter(); digests={p:hashlib.sha256() for p in ('fit','validation')}
    for group,filename in selected:
        raw=get(f"{ROOT}/data/{filename}.json"); data=json.loads(raw.decode())
        part='fit' if group in FIT else 'validation'; group_files[group]+=1
        digests[part].update(len(raw).to_bytes(8,'big'));digests[part].update(raw)
        for q in data.get('evidence_query_pairs',[]): group_bins[group][bucket(q.get('answer'))]+=1
    bypart={}
    for part,names in [('fit',FIT),('validation',VAL)]:
        c=Counter()
        for name in names:c.update(group_bins[name])
        bypart[part]={**{k:c[k] for k in BINS},'total':sum(c.values()),'json_sha256':digests[part].hexdigest()}
    total=sum(bypart[p]['total'] for p in bypart)
    out_count=sum(bypart[p][k] for p in bypart for k in ('lt_0','1_to_10','10_to_100','gt_100'))
    support=(out_count==10 and sum(bypart[p]['10_to_100'] for p in bypart)==10 and sum(bypart[p]['non_numeric_or_nonfinite'] for p in bypart)==0)
    report={'run':'R52 QUITE train-only answer range bins','status':'PERCENT_SCALE_PATTERN_SUPPORTED' if support else 'PERCENT_SCALE_PATTERN_UNSUPPORTED',
      'source_commit':COMMIT,'metadata_git_blob_sha1':blob,'metadata_sha256':hashlib.sha256(meta).hexdigest(),
      'official_validation_or_test_payloads_requested':False,'unapproved_group_payloads_requested':False,'problog_payloads_requested':False,
      'selected_subnetworks':len(selected),'json_payload_requests':len(selected),'groups':{g:{'subnetworks':group_files[g],**{k:group_bins[g][k] for k in BINS},'total':sum(group_bins[g].values())} for g in sorted(ALLOWED)},
      'partitions':bypart,'total_answers':total,'r51_out_of_range_count_reference':10,'coarse_range_explanation_supported':support,
      'bin_definition':{'lt_0':'x < 0','eq_0':'x = 0','0_to_1':'0 < x < 1','eq_1':'x = 1','1_to_10':'1 < x <= 10','10_to_100':'10 < x <= 100','gt_100':'x > 100','non_numeric_or_nonfinite':'not finite numeric scalar'},
      'retained_exact_answer_values':False,'retained_ids_or_text':False,'models_fit_or_predictions_made':False,
      'runtime':{'python':sys.version.split()[0],'platform':platform.platform()}}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2,sort_keys=True))

if __name__=='__main__':main()
