#!/usr/bin/env python3
"""Aggregate-only FLDx2 train safe-Horn scope profiler (R60)."""
import argparse, collections, hashlib, json, re, platform, sys
from pathlib import Path
import pyarrow, pyarrow.parquet as pq
SHA='fd6c71ab50e05c0cc633cb8d7df3b03b9697d3e5afd0651b5460332e7fd2d429'
SIZE=146752870
PRE={('that blaring keenness happens.','{b}'),('this bubbling cheever does not occurs.','¬{a}')}
TOK=re.compile(r'->|¬|&|\bv\b|\(E?[xyz]\):|\{[A-Z]{1,2}\}(?:\{[a-z]{1,2}\}|[xyz])?|[()]')
FACT=re.compile(r'(?:^|\s)fact\d+:\s*')
def norm(s): return ' '.join(s.casefold().split())
def splitfacts(s):
    ms=list(FACT.finditer(s)); return [s[m.end():ms[i+1].start() if i+1<len(ms) else len(s)].strip() for i,m in enumerate(ms)]
def parse(s):
    ts=TOK.findall(s); joined=''.join(ts); raw=re.sub(r'\s+','',s)
    if not ts or joined!=raw: raise ValueError('token')
    i=0
    def expr(minp=0):
      nonlocal i
      if i>=len(ts): raise ValueError('eof')
      t=ts[i]; i+=1
      if t=='¬': n=('not',expr(4))
      elif t=='(':
        n=expr()
        if i>=len(ts) or ts[i]!=')': raise ValueError('paren')
        i+=1
      elif t.startswith('(') and t.endswith(':'):
        n=('q',t[1:-2],expr())
      elif t.startswith('{'): n=('a',t)
      else: raise ValueError('atom')
      while i<len(ts):
        op=ts[i]; p={'&':3,'v':2,'->':1}.get(op,-1)
        if p<minp: break
        i+=1; rhs=expr(p+(0 if op=='->' else 1)); n=({'&':'and','v':'or','->':'imp'}[op],n,rhs)
      return n
    ast=expr()
    if i!=len(ts): raise ValueError('tail')
    return ast
def atoms(n):
 if n[0]=='a': return [n[1]]
 if n[0]=='not': return atoms(n[1])
 return sum((atoms(x) for x in n[1:] if isinstance(x,tuple)),[])
def islit(n): return n[0]=='a' or (n[0]=='not' and n[1][0]=='a')
def conj_lits(n): return (islit(n) or n[0]=='and' and conj_lits(n[1]) and conj_lits(n[2]))
def vars_(n): return {v for a in atoms(n) for v in re.findall(r'\{([a-z]{1,2})\}|([xyz])',a) for v in v if v}
def safe_prem(n):
 if n[0]=='q' and n[1].startswith('E'): return False
 if n[0]=='q':
  body=n[2]
  if body[0]=='imp': return conj_lits(body[1]) and islit(body[2]) and vars_(body[2])<=vars_(body[1]) and n[1] in vars_(body[1])|vars_(body[2])
  return conj_lits(body)
 return conj_lits(n) and not vars_(n)
def nodes(n): return 1+sum(nodes(x) for x in n[1:] if isinstance(x,tuple))
def canon(n): return json.dumps(n,separators=(',',':'),ensure_ascii=False)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True);ap.add_argument('--output',required=True);a=ap.parse_args();p=Path(a.input)
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 if p.stat().st_size!=SIZE or h!=SHA: raise SystemExit('pinned shard mismatch')
 q=pq.ParquetFile(p); s=collections.Counter(); labels=collections.Counter(); world=collections.Counter(); proofs=collections.Counter(); parsefail=0; candidates=0; blocks=collections.Counter(); nodebins=collections.Counter(); dup=collections.Counter(); fingerprints=set(); preview=0; agreement_rows=0
 for batch in q.iter_batches(batch_size=512):
  for r in batch.to_pylist():
   key=(norm(r.get('hypothesis') or ''),norm(r.get('hypothesis_formula') or ''))
   if key in PRE: preview+=1; continue
   s['rows']+=1
   forms=splitfacts(r.get('facts_formula') or '')
   try:
    ps=[parse(x) for x in forms]; hyp=parse(r.get('hypothesis_formula') or '')
   except ValueError: parsefail+=1; continue
   if not islit(hyp) or vars_(hyp): continue
   if not ps or not all(safe_prem(x) for x in ps): continue
   atoms_all=sum((atoms(x) for x in ps+[hyp]),[])
   n=sum(nodes(x) for x in ps+[hyp])
   if len(forms)>8 or len(set(atoms_all))>16 or n>20: continue
   if r.get('proof_label') is None or r.get('world_assump_label') is None: continue
   candidates+=1; labels[str(r['proof_label'])]+=1; world[str(r['proof_label'])+'|'+str(r['world_assump_label'])]+=1
   proofs[str(len(r.get('proofs') or []))]+=1; blocks[str(len(forms))]+=1; nodebins[str(n)]+=1
   fp=hashlib.sha256(('\0'.join(canon(x) for x in ps+[hyp])).encode()).hexdigest();dup[fp]+=1
 result={'status':'PENDING_AUDIT','n_rows':s['rows'],'excluded_preview_rows':preview,'candidate_rows':candidates,'proof_label_counts':dict(labels),'label_crosstab':dict(world),'proof_list_support':dict(proofs),'fact_rule_block_counts':dict(blocks),'node_counts':dict(nodebins),'duplicate_fingerprint_excess':sum(v-1 for v in dup.values()),'tree_fingerprint_set_sha256':hashlib.sha256('\n'.join(sorted(dup)).encode()).hexdigest(),'parse_failures':parsefail,'parser_agreement':None,'shard_bytes':p.stat().st_size,'shard_sha256':h,'dataset_revision':'4ed4bc0dac57ebe4b34020070f29f8105d672e57','python':sys.version,'platform':platform.platform(),'pyarrow':pyarrow.__version__}
 result['status']='SCOPE_PASS' if candidates>=10000 and min(labels.values(),default=0)>=1000 else 'SCOPE_FAIL'
 Path(a.output).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
if __name__=='__main__': main()
