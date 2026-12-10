#!/usr/bin/env python3
"""R53: report only multiplicity summaries of negative answers in R51 train groups."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,math,platform,sys,urllib.request
from collections import Counter,defaultdict
from pathlib import Path

COMMIT="2d5197b867452da937ab9cd44091ec962da8a0b4"; ROOT=f"https://raw.githubusercontent.com/boschresearch/quite-emnlp24/{COMMIT}/data/quite-corpus"
META_BLOB="0d568d0e7d92151994e374c2ffc55a6e6d3de55d"; FIT={"ALARM","ASIA","CHILD","HAILFINDER","INSURANCE","MUNIN"}; VAL={"SACHS","WATER"}; ALLOWED=FIT|VAL
def get(u):
 req=urllib.request.Request(u,headers={"User-Agent":"legacy-architecture-revival-r53-audit"})
 with urllib.request.urlopen(req,timeout=45) as r:
  if r.status!=200: raise RuntimeError(f"HTTP {r.status}")
  return r.read()
def summarize(values):
 c=Counter(values)
 return {"negative_answers":sum(c.values()),"distinct_negative_values":len(c),"largest_multiplicity":max(c.values(),default=0)}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 meta=get(f"{ROOT}/Metadata.csv"); blob=hashlib.sha1(b"blob "+str(len(meta)).encode()+b"\0"+meta).hexdigest()
 if blob!=META_BLOB:raise RuntimeError(f"metadata blob mismatch: {blob}")
 rows=list(csv.DictReader(io.StringIO(meta.decode())))
 sel=[(r['network_name'].strip(),r['filename'].strip()) for r in rows if r['split'].strip().casefold()=='train' and r['network_name'].strip() in ALLOWED]
 if {g for g,_ in sel}!=ALLOWED:raise RuntimeError("allowlist mismatch")
 group_values=defaultdict(list);group_counts=Counter();answer_total=Counter();nonfinite=Counter();dig={k:hashlib.sha256() for k in ('fit','validation')}
 for group,fn in sel:
  raw=get(f"{ROOT}/data/{fn}.json"); data=json.loads(raw.decode()); part='fit' if group in FIT else 'validation';dig[part].update(len(raw).to_bytes(8,'big'));dig[part].update(raw)
  group_counts[group]+=1
  for q in data.get('evidence_query_pairs',[]):
   x=q.get('answer');answer_total[part]+=1
   if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x):nonfinite[part]+=1
   elif x<0:group_values[group].append(x)
 allvals={part:[x for g in (FIT if part=='fit' else VAL) for x in group_values[g]] for part in ('fit','validation')}
 counts={g:summarize(group_values[g])|{'subnetworks':group_counts[g]} for g in sorted(ALLOWED)}
 parts={p:summarize(allvals[p])|{'answers_total':answer_total[p],'nonfinite_or_nonnumeric':nonfinite[p],'json_sha256':dig[p].hexdigest()} for p in ('fit','validation')}
 overall=summarize(allvals['fit']+allvals['validation']); support=overall['distinct_negative_values']==1 and overall['largest_multiplicity']==10 and sum(nonfinite.values())==0
 report={'run':'R53 QUITE negative-answer multiplicity diagnostic','status':'SINGLE_SENTINEL_PATTERN_SUPPORTED' if support else 'SINGLE_SENTINEL_PATTERN_UNSUPPORTED','source_commit':COMMIT,'metadata_git_blob_sha1':blob,'metadata_sha256':hashlib.sha256(meta).hexdigest(),'selected_subnetworks':len(sel),'json_payload_requests':len(sel),'official_validation_or_test_payloads_requested':False,'unapproved_groups_requested':False,'problog_payloads_requested':False,'overall':overall,'partitions':parts,'groups':counts,'single_sentinel_pattern_supported':support,'retained_negative_numeric_values':False,'retained_answer_ids_or_text':False,'models_fit_or_predictions_made':False,'runtime':{'python':sys.version.split()[0],'platform':platform.platform()}}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__':main()
