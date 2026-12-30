#!/usr/bin/env python3
"""Independent AST and semantic parity replay with benchmark QE adapter."""
from __future__ import annotations
import argparse, hashlib, json, math
from collections import defaultdict
from importlib.metadata import version
from pathlib import Path
from problog import get_evaluatable
from problog.errors import InconsistentEvidenceError
from problog.program import PrologString

ROOT=Path(__file__).resolve().parents[2]
DEFAULT=ROOT/'results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl'
GROUPS={'ALARM','ASIA','CHILD','INSURANCE','MUNIN'}
def sha(b): return hashlib.sha256(b).hexdigest()
def ir(n):
 k=type(n).__name__
 if k=='AnnotatedDisjunction': return {'t':'ad','h':[ir(x) for x in n.heads],'b':ir(n.body) if n.body is not None else None}
 if k=='Clause': return {'t':'clause','h':ir(n.head),'b':ir(n.body)}
 if k=='Not': return {'t':'not','x':ir(n.args[0])}
 if k in {'And','Or'}: return {'t':k.lower(),'xs':[ir(x) for x in n.args]}
 if k=='Constant': return {'t':'constant','s':str(n)}
 if k=='Term':
  p=getattr(n,'probability',None)
  if n.arity==0 and p is None: return {'t':'symbol','s':str(n)}
  return {'t':'term','f':str(n.functor),'a':[ir(x) for x in n.args],'p':None if p is None else str(p)}
 raise TypeError(k)
def render(x):
 t=x['t']
 if t in {'symbol','constant'}: return x['s']
 if t=='term':
  a=x['f']+('('+', '.join(map(render,x['a']))+')' if x['a'] else '')
  return (x['p']+'::' if x['p'] is not None else '')+a
 if t=='not':
  y=x['x']; s=render(y)
  return 'not ('+s+')' if y['t'] in {'and','or','clause','ad'} else 'not '+s
 if t=='and': return ', '.join(map(render,x['xs']))
 if t=='or': return '; '.join(map(render,x['xs']))
 if t=='clause': return render(x['h'])+' :- '+render(x['b'])
 if t=='ad':
  s='; '.join(map(render,x['h']))
  return s if x['b'] is None else s+' :- '+render(x['b'])
 raise ValueError(t)
def adapt_query_markers(program):
 """Benchmark source query(Goal,true) stores an annotation; ProbLog needs query(Goal)."""
 nodes=[ir(n) for n in PrologString(program)]
 changes=[]
 def walk(x):
  if x['t']=='term' and x['f']=='query' and len(x['a'])==2 and x['a'][1]=={'t':'symbol','s':'true'}:
   x['a']=x['a'][:1]; changes.append(1)
  for key in ('h','b','x'):
   if isinstance(x.get(key),dict): walk(x[key])
  for key in ('a','xs','h'):
   if isinstance(x.get(key),list):
    for y in x[key]: walk(y)
 for n in nodes: walk(n)
 return '\n'.join(render(n)+'.' for n in nodes),len(changes)
def solve(p):
 p,n=adapt_query_markers(p)
 try: vals=get_evaluatable().create_from(PrologString(p)).evaluate()
 except InconsistentEvidenceError: return {'status':'inconsistent_evidence','probability':None,'adapter_changes':n}
 except Exception as e: return {'status':'solver_error:'+type(e).__name__,'probability':None,'adapter_changes':n}
 if len(vals)!=1: return {'status':'no_query_binding' if len(vals)==0 else 'multiple_query_bindings','probability':None,'adapter_changes':n,'result_count':len(vals)}
 try: v=float(next(iter(vals.values())))
 except Exception: return {'status':'non_numeric_result','probability':None,'adapter_changes':n}
 if not math.isfinite(v): return {'status':'non_finite_result','probability':None,'adapter_changes':n}
 return {'status':'numeric','probability':v,'adapter_changes':n}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--train-jsonl',type=Path,default=DEFAULT);ap.add_argument('--run-dir',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 sb=a.train_jsonl.resolve(strict=True).read_bytes(); rows=[json.loads(z) for z in sb.decode().splitlines() if z]
 rd=a.run_dir.resolve(strict=True); m=json.loads((rd/'manifest.json').read_text()); ib=(rd/'fit_ir.jsonl').read_bytes(); encoded=[json.loads(z) for z in ib.decode().splitlines() if z]
 if m['source_sha256']!=sha(sb) or m['ir_sha256']!=sha(ib) or len(rows)!=len(encoded): raise ValueError('source/IR binding failure')
 op=defaultdict(list); cp=defaultdict(list); qes=[]; checked=0
 for r,e in zip(rows,encoded):
  if r.get('split')!='train' or r.get('group') not in GROUPS: raise ValueError('fit-only gate')
  if any(r.get(k)!=e.get(k) for k in ('group','subnetwork','split','kind','record_index')): raise ValueError('identity mismatch')
  if sha(r['target'].encode())!=e['source_target_sha256']: raise ValueError('target hash mismatch')
  nodes=[ir(n) for n in PrologString(r['target'])]
  if nodes!=e['ir'] or '\n'.join(render(n)+'.' for n in nodes)!=e['compiled_target']: raise ValueError('AST/IR mismatch')
  if [ir(n) for n in PrologString(e['compiled_target'])]!=e['ir']: raise ValueError('reparse mismatch')
  checked+=1; net=(r['group'],r['subnetwork'])
  if r['kind']=='premise': op[net].append(r['target']); cp[net].append(e['compiled_target'])
  else: qes.append((r,e,net))
 results=[]; mism=[]; maxdiff=0.;
 for r,e,net in qes:
  x=solve('\n'.join(op[net])+'\n'+r['target']); y=solve('\n'.join(cp[net])+'\n'+e['compiled_target'])
  eq=x['status']==y['status']; d=None
  if eq and x['status']=='numeric': d=abs(x['probability']-y['probability']);maxdiff=max(maxdiff,d);eq=d<=1e-12
  row={'group':r['group'],'subnetwork':r['subnetwork'],'record_index':r['record_index'],'original':x,'compiled':y,'absolute_difference':d,'status':'PASS' if eq else 'MISMATCH'}
  results.append(row)
  if not eq:mism.append(row)
 counts=defaultdict(int)
 for x in results: counts[x['original']['status']]+=1
 status='PASS_AST_AND_ADAPTED_POSTERIOR_PARITY' if not mism and sum(counts.values())==len(qes) else 'FAIL_PARITY'
 rep={'study':'R80 fit-only typed AST IR roundtrip with benchmark query-marker adapter','status':status,'stage':'EXISTING_FIT_ONLY','problog_version':version('problog'),'source_sha256':sha(sb),'ir_sha256':sha(ib),'ast_rows_checked':checked,'query_rows_checked':len(results),'status_counts':dict(sorted(counts.items())),'query_marker_adapter_changes':sum(x['original']['adapter_changes'] for x in results),'mismatches':len(mism),'max_absolute_probability_difference':maxdiff,'query_results':results,'development_confirmation_test_accessed':False,'model_run':False,'efficiency_claim':False,'limits':['Adapter is a diagnostic interpretation of the official query(Goal,true) annotation as a request to execute query(Goal); validate against benchmark documentation or source conventions before promoting to a learned pipeline.','Only fit partition used; not independent language semantic annotation.','No H1/H2/H3 or efficiency test.']}
 a.output.resolve().write_text(json.dumps(rep,indent=2,sort_keys=True)+'\n')
 print(json.dumps({k:rep[k] for k in ('status','ast_rows_checked','query_rows_checked','status_counts','query_marker_adapter_changes','mismatches','max_absolute_probability_difference')},sort_keys=True))
 if status!='PASS_AST_AND_ADAPTED_POSTERIOR_PARITY': raise SystemExit(1)
if __name__=='__main__':main()
