"""Independent aggregate replay of the WHiC exact-reversed-positive proxy."""
from __future__ import annotations
import hashlib,json,os,sys
from collections import defaultdict,Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
import spacy,en_core_web_sm
from experiments.natlog_h1.whic_provider_adapters import parse_whic_tsv_line
BASE=Path('/tmp/legacy-whic-train-dev'); TAG=os.environ.get('WHIC_FIT_RUN_TAG','fit_attempt003')
B={'train':(1521231,'a504076cb1a35cebac32ea11bf6bd2984c58bb91','4055318b5ee5bde0fb3c240dd7f939840dd0fd88a4c58822242b8cbc47a10972',15002),
   'dev':(162799,'218291676128b058fb5553a89cb4e78d9274d597','48718ab116fdc3e47b97e5f0f80ee40086a3af918db022c3f50ad318f1e29186',1631)}
def h(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def key(r):return tuple(sorted((r.target_left.casefold(),r.target_right.casefold())))
def quad(r):return(r.context_left,r.target_left,r.context_right,r.target_right)
def inverse(r):return(r.context_right,r.target_right,r.context_left,r.target_left)
def main():
 rows={}; groups={}; source_meta={}
 for s,(n,bid,dig,_) in B.items():
  raw=(BASE/f'{s}.tsv').read_bytes()
  if len(raw)!=n or blob(raw)!=bid or h(raw)!=dig:raise RuntimeError(f'{s} source binding mismatch')
  rows[s]=[parse_whic_tsv_line(line,i+1) for i,line in enumerate(raw.decode().splitlines())]
  g=defaultdict(list)
  for i,r in enumerate(rows[s]):g[key(r)].append(i)
  groups[s]=g
 overlap=set(groups['train'])&set(groups['dev']); nlp=spacy.load('en_core_web_sm'); eligible={}; locatable={}
 for s in ('train','dev'):
  keep=[i for i,r in enumerate(rows[s]) if key(r) not in overlap]
  stream=[]
  for i in keep:stream.extend(((i,'L',rows[s][i].context_left),(i,'R',rows[s][i].context_right)))
  docs=nlp.pipe((x[2] for x in stream),batch_size=256); sides=defaultdict(dict)
  for meta,doc in zip(stream,docs):
   i,side,_=meta; target=rows[s][i].target_left if side=='L' else rows[s][i].target_right
   matches=[t for t in doc if t.text==target]
   if len(matches)==1:tok=matches[0]
   elif len(matches)==0:
    matches=[t for t in doc if t.lemma_.casefold()==target.casefold()]
    if len(matches)!=1:continue
    tok=matches[0]
   else:continue
   sides[i][side]=tok.pos_
  locatable[s]=sum(1 for i in keep if 'L' in sides[i] and 'R' in sides[i])
  eligible[s]=[i for i in keep if sides[i].get('L')=='NOUN' and sides[i].get('R')=='NOUN']
  if len(eligible[s])!=B[s][3]:raise RuntimeError(f'{s} eligible count mismatch')
 pred=[line.split('\t') for line in (BASE/TAG/'dev_predictions.tsv').read_text().splitlines()[1:]]
 if len(pred)!=len(eligible['dev']):raise RuntimeError('dev prediction count mismatch')
 positive={s:{quad(rows[s][i]) for i in eligible[s] if rows[s][i].label==1} for s in rows}
 result_s={}
 for s in rows:
  labels=[rows[s][i].label for i in eligible[s]]; neg=Counter(); rank={original:j for j,original in enumerate(eligible[s])}; details={}
  for i in eligible[s]:
   r=rows[s][i]
   if r.label==0:neg['EXACT_REVERSED_POSITIVE_COUNTERPART' if inverse(r) in positive[s] else 'NO_EXACT_COUNTERPART_FOUND']+=1
  if s=='dev':
   for cls in ('EXACT_REVERSED_POSITIVE_COUNTERPART','NO_EXACT_COUNTERPART_FOUND'):
    ids=[i for i in eligible[s] if rows[s][i].label==0 and ('EXACT_REVERSED_POSITIVE_COUNTERPART' if inverse(rows[s][i]) in positive[s] else 'NO_EXACT_COUNTERPART_FOUND')==cls]
    ranks=[rank[i] for i in ids]
    details[cls]={}
    for arm,col in [('B_seed7301',4),('C_seed7301',9)]:
     yhat=[int(pred[j][col]) for j in ranks]
     details[cls][arm]={'n':len(ids),'tn':sum(x==0 for x in yhat),'fp':sum(x==1 for x in yhat),'negative_recall':sum(x==0 for x in yhat)/len(yhat)}
  result_s[s]={'eligible':len(eligible[s]),'positive':sum(labels),'negative':len(labels)-sum(labels),'negative_proxy_counts':dict(neg),'dev_negative_metrics':details if s=='dev' else None}
 out={'status':'PASS_INDEPENDENT_LABEL_PROXY_REPLAY','source_commit':'d3847c4009874017b39680d942755ebfcd0f6965','cross_split_overlap_pair_groups':len(overlap),'parser_model':en_core_web_sm.__version__,'splits':result_s,'test_fetched':False,'test_accessed':False,'payload_rows_emitted':False}
 print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':main()
