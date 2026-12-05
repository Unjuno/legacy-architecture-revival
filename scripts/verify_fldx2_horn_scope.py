#!/usr/bin/env python3
"""Independent R60 verifier. Uses a Pratt parser, not profiler code."""
import argparse, collections, hashlib, json, re, sys
from pathlib import Path
import pyarrow, pyarrow.parquet as pq
EXPECTED='fd6c71ab50e05c0cc633cb8d7df3b03b9697d3e5afd0651b5460332e7fd2d429'; NBYTES=146752870
LEX=re.compile(r'->|¬|&|\bv\b|\(E?[xyz]\):|\{[A-Z]{1,2}\}(?:\{[a-z]{1,2}\}|[xyz])?|[()]')
SPLIT=re.compile(r'(?:^|\s)fact\d+:\s*')
SKIP={('that blaring keenness happens.','{b}'),('this bubbling cheever does not occurs.','¬{a}')}
def pieces(s):
 ms=list(SPLIT.finditer(s)); return [s[m.end():ms[j+1].start() if j+1<len(ms) else len(s)].strip() for j,m in enumerate(ms)]
def tree(s):
 tok=LEX.findall(s); compact=re.sub(r'\s+','',s)
 if ''.join(tok)!=compact: raise ValueError
 # Pratt parser, right associative implication
 pos=0; prec={'->':1,'v':2,'&':3}
 def expr(level=0):
  nonlocal pos
  if pos==len(tok): raise ValueError
  x=tok[pos];pos+=1
  if x=='¬': left=('not',expr(4))
  elif x=='(':
   left=expr()
   if pos==len(tok) or tok[pos]!=')': raise ValueError
   pos+=1
  elif x.startswith('(') and x.endswith(':'): left=('q',x[1:-2],expr())
  elif x.startswith('{'): left=('a',x)
  else: raise ValueError
  while pos<len(tok) and prec.get(tok[pos],-1)>=level:
   op=tok[pos];pos+=1; p=prec[op]; right=expr(p if op=='->' else p+1)
   left=({'->':'imp','v':'or','&':'and'}[op],left,right)
  return left
 ans=expr()
 if pos!=len(tok): raise ValueError
 return ans
def allatoms(x):
 if x[0]=='a': return [x[1]]
 out=[]
 for y in x[1:]:
  if isinstance(y,tuple): out+=allatoms(y)
 return out
def variables(x):
 out=set()
 for a in allatoms(x):
  out.update(re.findall(r'\{([a-z]{1,2})\}|([xyz])',a)[0][0:1])
  out.update(z for pair in re.findall(r'\{([a-z]{1,2})\}|([xyz])',a) for z in pair if z)
 return out
def literal(x): return x[0]=='a' or x[0]=='not' and x[1][0]=='a'
def litset(x): return [x] if literal(x) else litset(x[1])+litset(x[2]) if x[0]=='and' else None
def allowed(x):
 if x[0]=='q':
  if x[1][0]=='E': return False
  b=x[2]
  if b[0]=='imp':
   ant=litset(b[1]); con=litset(b[2])
   return ant is not None and con is not None and len(con)==1 and variables(b[2])<=variables(b[1]) and x[1] in variables(b[1])|variables(b[2])
  return litset(b) is not None
 return litset(x) is not None and not variables(x)
def count(x):return 1+sum(count(y) for y in x[1:] if isinstance(y,tuple))
def canonical(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True);ap.add_argument('--profile',required=True);ap.add_argument('--output',required=True);a=ap.parse_args();p=Path(a.input)
 if p.stat().st_size!=NBYTES or hashlib.sha256(p.read_bytes()).hexdigest()!=EXPECTED: raise SystemExit('pinned shard mismatch')
 agg=collections.Counter(); lab=collections.Counter(); fail=0; seen=collections.Counter(); support=collections.Counter(); byblocks=collections.Counter(); nodes=collections.Counter()
 for batch in pq.ParquetFile(p).iter_batches(batch_size=512):
  for r in batch.to_pylist():
   k=(' '.join((r.get('hypothesis') or '').casefold().split()),' '.join((r.get('hypothesis_formula') or '').casefold().split()))
   if k in SKIP: agg['excluded']+=1;continue
   agg['rows']+=1
   try: pp=[tree(f) for f in pieces(r.get('facts_formula') or '')]; hh=tree(r.get('hypothesis_formula') or '')
   except ValueError: fail+=1; continue
   if not pp or not literal(hh) or variables(hh) or not all(allowed(x) for x in pp):continue
   aa=sum((allatoms(x) for x in pp+[hh]),[]); nn=sum(count(x) for x in pp+[hh])
   if len(pp)>8 or len(set(aa))>16 or nn>20 or r.get('proof_label') is None or r.get('world_assump_label') is None:continue
   agg['candidate']+=1;lab[str(r['proof_label'])]+=1;support[str(len(r.get('proofs') or []))]+=1;byblocks[str(len(pp))]+=1;nodes[str(nn)]+=1
   seen[hashlib.sha256('|'.join(canonical(x) for x in pp+[hh]).encode()).hexdigest()]+=1
 actual={'candidate_rows':agg['candidate'],'proof_label_counts':dict(lab),'proof_list_support':dict(support),'fact_rule_block_counts':dict(byblocks),'node_counts':dict(nodes),'duplicate_fingerprint_excess':sum(v-1 for v in seen.values()),'tree_fingerprint_set_sha256':hashlib.sha256('\n'.join(sorted(seen)).encode()).hexdigest(),'parse_failures':fail,'excluded_preview_rows':agg['excluded'],'n_rows':agg['rows']}
 given=json.loads(Path(a.profile).read_text()); keys=list(actual); mismatches={k:{'expected':actual[k],'profile':given.get(k)} for k in keys if actual[k]!=given.get(k)}
 out={'status':'INDEPENDENT_AUDIT_PASS' if not mismatches and given.get('shard_sha256')==EXPECTED else 'INDEPENDENT_AUDIT_FAIL','mismatches':mismatches,'recomputed':actual,'implementation':'independent Pratt parser; no profiler imports','python':sys.version,'pyarrow':pyarrow.__version__}
 Path(a.output).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
