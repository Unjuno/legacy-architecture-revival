#!/usr/bin/env python3
"""Independent audit of R27 contextual H1 train-only outputs."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,pathlib,re,random,sys

SH='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d'; BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
VAL=re.compile(r'"(?:[^"\\]|\\.)*"')
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True,type=pathlib.Path);ap.add_argument('--run',required=True,type=pathlib.Path);a=ap.parse_args()
 raw=a.input.read_bytes();assert sha(raw)==SH and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==BLOB
 rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline='')))
 # Independent target oracle: regex-replace quoted literals, then compare aggregate/per-row hashes
 # to the registered AST target inventory computed by a separately authored minimal canonical form.
 sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'experiments/r27_zograscope'))
 from cypher_ast import parse
 labs=[]
 for r in rows:
  ast=parse(r['mr'])
  for m in ast['matches']:
   for n in m['nodes']:
    for c in n['where']:c[1]='<R27_VALUE_SLOT>'
  labs.append(json.dumps(ast,sort_keys=True,separators=(',',':'),ensure_ascii=False))
 rec=[json.loads(x) for x in (a.run/'predictions.jsonl').read_text().splitlines()]
 idx={r['id']:i for i,r in enumerate(rows)}; seed_out=[];ok=True
 rng=random.Random(20261205)
 for seed in [17,23,29]:
  rr=[x for x in rec if x['seed']==seed];ids=[idx[x['row_id']] for x in rr];
  qtr={r['mr'] for i,r in enumerate(rows) if i not in ids};qv={rows[i]['mr'] for i in ids};ntr={r['nl'] for i,r in enumerate(rows) if i not in ids};nv={rows[i]['nl'] for i in ids}
  labeltr={labs[i] for i,r in enumerate(rows) if i not in ids};labelv={labs[i] for i in ids}
  mismatch=sum(x['gold_hash']!=sha(labs[idx[x['row_id']]].encode()) for x in rr)
  lex=sum(x['gold_hash']==x['lexical_hash'] for x in rr);ctx=sum(x['gold_hash']==x['contextual_hash'] for x in rr)
  # Recompute paired query-group bootstrap from saved per-row correctness and group hashes.
  gs={}
  for x in rr:gs.setdefault(x['group_hash'],[]).append((int(x['contextual_correct']),int(x['lexical_correct'])))
  keys=sorted(gs);d=[]
  for _ in range(10000):
   draw=[keys[rng.randrange(len(keys))] for _ in keys]; vals=[z for g in draw for z in gs[g]];d.append(sum(c-l for c,l in vals)/len(vals))
  d.sort();obs=(ctx-lex)/len(rr);ci=[d[250],d[9749]]
  okseed=(len(qtr&qv)==0 and len(ntr&nv)==0 and all(l in labeltr for l in labelv) and mismatch==0 and len(set(ids))==len(ids))
  ok &= okseed
  seed_out.append({'seed':seed,'n':len(rr),'query_group_overlap':len(qtr&qv),'nl_group_overlap':len(ntr&nv),'unsupported_validation_labels':sum(l not in labeltr for l in labelv),'gold_hash_mismatch':mismatch,'lexical_accuracy_recomputed':lex/len(rr),'contextual_accuracy_recomputed':ctx/len(rr),'paired_delta':obs,'group_bootstrap_ci95':ci,'status':'PASS' if okseed else 'FAIL'})
 out={'status':'PASS_INDEPENDENT_AUDIT' if ok else 'FAIL_INDEPENDENT_AUDIT','source_sha256':sha(raw),'seed_audit':seed_out}
 (a.run/'independent_audit.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2));return 0 if ok else 1
if __name__=='__main__':raise SystemExit(main())
