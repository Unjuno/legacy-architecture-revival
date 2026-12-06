#!/usr/bin/env python3
"""Independent train-only verifier; intentionally does not import R27's parser."""
from __future__ import annotations
import argparse,csv,hashlib,json,pathlib,re,subprocess,io
SHA='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d'
BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
EXPECTED=2905
FIX=[
 'MATCH (x0:Person WHERE x0.name = "Alice")-[:KNOWS]-(x1:Person)\nMATCH (x1:Person)-[:HAS_PHONE]-(x2:Phone WHERE x2.phoneNo = "555")\nRETURN COUNT(DISTINCT x0)',
 'MATCH (x0:Officer WHERE x0.name = "O\\\"Neil" AND x0.rank = "Inspector")-[:INVESTIGATED_BY]-(x1:Crime)\nRETURN x0.name',
 'MATCH (x0:Crime)-[:OCCURRED_AT]-(x1:Location WHERE x1.address = "Main St")\nRETURN x0.date\nORDER BY x0.date DESC\nLIMIT 1',
]
def h(b): return hashlib.sha256(b).hexdigest()
def scan(s):
 out=[]; i=0
 while i<len(s):
  c=s[i]
  if c.isspace(): i+=1; continue
  if c=='"':
   j=i+1; esc=False
   while j<len(s):
    if esc: esc=False
    elif s[j]=='\\': esc=True
    elif s[j]=='"': j+=1; break
    j+=1
   if j>len(s) or s[j-1]!='"': raise ValueError('unterminated string')
   out.append(s[i:j]); i=j; continue
  if c.isalpha() or c=='_':
   j=i+1
   while j<len(s) and (s[j].isalnum() or s[j]=='_'): j+=1
   out.append(s[i:j]); i=j; continue
  if c.isdigit():
   j=i+1
   while j<len(s) and s[j].isdigit(): j+=1
   out.append(s[i:j]); i=j; continue
  if s[i:i+2] in ('->','<-','<=','>=','<>'):
   out.append(s[i:i+2]); i+=2; continue
  if c in '(),.[]:=<>-': out.append(c); i+=1; continue
  raise ValueError(f'unsupported character at {i}')
 return out
class Read:
 def __init__(self,t): self.t=t; self.p=0
 def get(self):
  if self.p==len(self.t): raise ValueError('unexpected end')
  x=self.t[self.p]; self.p+=1; return x
 def take(self,x):
  y=self.get()
  if y.casefold()!=x.casefold(): raise ValueError(f'expected {x}, got {y}')
 def word(self):
  x=self.get()
  if not re.fullmatch('[A-Za-z_][A-Za-z0-9_]*',x): raise ValueError(f'not an identifier: {x}')
  return x
 def expression(self):
  v=self.word()
  if self.p<len(self.t) and self.t[self.p]=='.': self.p+=1; return [v,self.word()]
  return [v,None]
 def node(self):
  self.take('('); v=self.word(); self.take(':'); label=self.word(); cond=[]
  if self.p<len(self.t) and self.t[self.p].casefold()=='where':
   self.p+=1
   while True:
    lhs=self.expression(); self.take('='); val=json.loads(self.get())
    if not isinstance(val,str): raise ValueError('equality values must be strings')
    cond.append([lhs,val])
    if self.p<len(self.t) and self.t[self.p].casefold()=='and': self.p+=1
    else: break
  self.take(')'); return {'var':v,'label':label,'where':cond}
 def path(self):
  ns=[self.node()]; rs=[]
  while self.p<len(self.t) and self.t[self.p]=='-':
   self.p+=1; self.take('['); self.take(':'); rs.append(self.word()); self.take(']'); self.take('-'); ns.append(self.node())
  return {'nodes':ns,'rels':rs}
 def query(self):
  ms=[]
  while self.p<len(self.t) and self.t[self.p].casefold()=='match': self.p+=1; ms.append(self.path())
  if not ms: raise ValueError('missing MATCH')
  self.take('RETURN')
  if self.p<len(self.t) and self.t[self.p].casefold()=='count':
   self.p+=1; self.take('('); self.take('DISTINCT'); v=self.word(); self.take(')'); ret={'kind':'count_distinct','var':v}
  else: ret={'kind':'expr','value':self.expression()}
  order=None; limit=None
  if self.p<len(self.t) and self.t[self.p].casefold()=='order':
   self.p+=1; self.take('BY'); val=self.expression(); direction=self.get().upper()
   if direction not in ('ASC','DESC'): raise ValueError('bad direction')
   order={'value':val,'direction':direction}
  if self.p<len(self.t) and self.t[self.p].casefold()=='limit': self.p+=1; limit=int(self.get())
  if self.p!=len(self.t): raise ValueError(f'trailing token {self.t[self.p]}')
  return {'matches':ms,'return':ret,'order':order,'limit':limit}
def parse(s): return Read(scan(s)).query()
def emit(a):
 parts=[]
 for path in a['matches']:
  def node(n):
   s='('+n['var']+':'+n['label']
   for i,(lhs,val) in enumerate(n['where']):
    s+=(' WHERE ' if i==0 else ' AND ')+lhs[0]+('.'+lhs[1] if lhs[1] else '')+' = '+json.dumps(val,ensure_ascii=False)
   return s+')'
  s=node(path['nodes'][0])
  for rel,n in zip(path['rels'],path['nodes'][1:]): s+='-[:'+rel+']-'+node(n)
  parts.append('MATCH '+s)
 r=a['return']
 parts.append('RETURN COUNT(DISTINCT '+r['var']+')' if r['kind']=='count_distinct' else 'RETURN '+r['value'][0]+('.'+r['value'][1] if r['value'][1] else ''))
 if a['order']: parts.append('ORDER BY '+a['order']['value'][0]+('.'+a['order']['value'][1] if a['order']['value'][1] else '')+' '+a['order']['direction'])
 if a['limit'] is not None: parts.append('LIMIT '+str(a['limit']))
 return '\n'.join(parts)
def compact(a): return json.dumps(a,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--input',required=True,type=pathlib.Path); ap.add_argument('--run',required=True,type=pathlib.Path); z=ap.parse_args()
 raw=z.input.read_bytes(); m=json.loads((z.run/'run_manifest.json').read_text()); errors=[]
 if h(raw)!=SHA or hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=BLOB: errors.append('source_digest')
 repo=pathlib.Path(__file__).resolve().parents[1]
 if m.get('registered_commit')!=subprocess.check_output(['git','rev-parse',m.get('registered_commit','HEAD')],cwd=repo,text=True).strip(): errors.append('commit_unavailable')
 for fn,key in [('experiments/r27_zograscope/audit_train_mechanics.py','runner_sha256'),('experiments/r27_zograscope/cypher_ast.py','parser_sha256'),('research/R27_WFST_TRAIN_MECHANICS_PLAN.md','protocol_sha256')]:
  try: frozen=subprocess.check_output(['git','show',m['registered_commit']+':'+fn],cwd=repo)
  except Exception: errors.append('registered_file_missing:'+fn); continue
  if h(frozen)!=m.get(key) or h((repo/fn).read_bytes())!=m.get(key): errors.append('code_hash:'+fn)
 if m.get('source_path')!='data/zograscope_train_v1.csv' or m.get('source_commit')!='b2f91718b1324fdf8c759131d0d7c47c0eb33373': errors.append('source_identity')
 if m.get('test_members_accessed') is not False or m.get('pole_graph_accessed') is not False or m.get('raw_examples_archived') is not False: errors.append('access_boundary')
 rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))); saved=[json.loads(x) for x in (z.run/'rows.jsonl').read_text().splitlines()]
 if len(rows)!=EXPECTED or len(saved)!=EXPECTED: errors.append('row_count')
 if [r['id'] for r in rows]!=[r['id'] for r in saved]: errors.append('id_order')
 for r,x in zip(rows,saved):
  try:
   a=parse(r['mr']); out=emit(a); again=parse(out); nodes={n['var'] for p in a['matches'] for n in p['nodes']}; edges=sum(len(p['rels']) for p in a['matches'])
   want={'id':r['id'],'query_sha256':h(r['mr'].encode()),'ast_sha256':h(compact(a)),'canonical_sha256':h(out.encode()),'reported_nodes':int(r['num_nodes']),'unique_nodes':len(nodes),'match_clauses':len(a['matches']),'relationship_occurrences':edges,'filter_count':sum(len(n['where']) for p in a['matches'] for n in p['nodes']),'return_kind':a['return']['kind'],'has_order':a['order'] is not None,'limit':a['limit']}
   if again!=a: errors.append('roundtrip:'+r['id'])
   if want!=x: errors.append('row_mismatch:'+r['id'])
   if len(nodes)!=int(r['num_nodes']): errors.append('num_nodes:'+r['id'])
  except Exception as e: errors.append('parse:'+r['id']+':'+type(e).__name__+':'+str(e))
 fx=[]
 for i,q in enumerate(FIX):
  try:
   a=parse(q); c=emit(a); b=parse(c)
   v={'id':i,'query_sha256':h(q.encode()),'canonical_sha256':h(c.encode()),'ast_sha256':h(compact(a)),'match_clauses':len(a['matches']),'nodes':len({n['var'] for p in a['matches'] for n in p['nodes']})}
   if b!=a: errors.append('fixture_roundtrip:'+str(i))
   fx.append(v)
  except Exception as e: errors.append('fixture_parse:'+str(i)+':'+str(e))
 if fx!=m.get('fixture_results'): errors.append('fixture_summary')
 summary={'rows':len(rows),'verified_rows':len(saved),'independent_errors':len(errors),'fixtures':len(FIX),'registered_status':m.get('status'),'source_sha256':h(raw),'test_members_accessed':m.get('test_members_accessed'),'pole_graph_accessed':m.get('pole_graph_accessed'),'independently_verified':not errors}
 report={'audit':'PASS' if not errors and m.get('status')=='PASS_MECHANICS_TRAIN_GRAMMAR' else 'FAIL','errors':errors,'summary':summary}
 (z.run/'independent_audit.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n'); print(json.dumps(report,indent=2,sort_keys=True)); return 0 if report['audit']=='PASS' else 1
if __name__=='__main__': raise SystemExit(main())
