"""Aggregate-only retrospective proxy audit for WHiC negative construction."""
from __future__ import annotations
import hashlib,json
from collections import defaultdict,Counter
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
import en_core_web_sm,spacy
from experiments.natlog_h1.whic_provider_adapters import parse_whic_tsv_line,locate_target_token
BASE=Path('/tmp/legacy-whic-train-dev'); RUN=BASE/'fit_attempt001'
B={'train':(1521231,'a504076cb1a35cebac32ea11bf6bd2984c58bb91','4055318b5ee5bde0fb3c240dd7f939840dd0fd88a4c58822242b8cbc47a10972',15002),
   'dev':(162799,'218291676128b058fb5553a89cb4e78d9274d597','48718ab116fdc3e47b97e5f0f80ee40086a3af918db022c3f50ad318f1e29186',1631)}
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def pair(r):return tuple(sorted((r.target_left.casefold(),r.target_right.casefold())))
def quad(r):return (r.context_left,r.target_left,r.context_right,r.target_right)
def swapped(r):return (r.context_right,r.target_right,r.context_left,r.target_left)
def main():
 raw={};rows={};groups={}
 for s,(size,bid,dig,_) in B.items():
  data=(BASE/f'{s}.tsv').read_bytes()
  if len(data)!=size or blob(data)!=bid or sha(data)!=dig:raise RuntimeError(f'{s} source binding mismatch')
  raw[s]=data;rows[s]=[parse_whic_tsv_line(line,i+1) for i,line in enumerate(data.decode('utf8').splitlines())]
  g=defaultdict(list)
  for i,r in enumerate(rows[s]):g[pair(r)].append(i)
  groups[s]=g
 overlap=set(groups['train'])&set(groups['dev']); keep={s:[i for i,r in enumerate(rows[s]) if pair(r) not in overlap] for s in rows}
 nlp=spacy.load('en_core_web_sm'); selected={s:[] for s in rows}
 for s in rows:
  rec=[]
  for i in keep[s]:
   r=rows[s][i];rec.extend(((r.context_left,r.target_left),(r.context_right,r.target_right)))
  docs=list(nlp.pipe((x[0] for x in rec),batch_size=256))
  for j,i in enumerate(keep[s]):
   try:
    a,_=locate_target_token(docs[j*2],rows[s][i].target_left);b,_=locate_target_token(docs[j*2+1],rows[s][i].target_right)
   except ValueError:continue
   if a.pos_=='NOUN' and b.pos_=='NOUN':selected[s].append(i)
  if len(selected[s])!=B[s][3]:raise RuntimeError(f'{s} eligible rows mismatch')
 preds=(RUN/'dev_predictions.tsv').read_text().splitlines(); fields=[x.split('\t') for x in preds[1:]]
 if len(fields)!=len(selected['dev']):raise RuntimeError('dev prediction count mismatch')
 idx={int(r[0]):r for r in fields}
 out={}
 for s in ('train','dev'):
  positives={quad(rows[s][i]) for i in selected[s] if rows[s][i].label==1}
  neg_class={i:('EXACT_REVERSED_POSITIVE_COUNTERPART' if swapped(rows[s][i]) in positives else 'NO_EXACT_COUNTERPART_FOUND') for i in selected[s] if rows[s][i].label==0}
  counts=Counter(neg_class.values()); detail={}
  if s=='dev':
   for cls in ('EXACT_REVERSED_POSITIVE_COUNTERPART','NO_EXACT_COUNTERPART_FOUND'):
    ids=[k for k,v in neg_class.items() if v==cls]; gold=[0]*len(ids)
    for arm in ('B7301','C7301'):
     col=4 if arm=='B7301' else 9
     # Eligible row ranks preserve selected[] order.
     ranks=[rank for rank,original in enumerate(selected[s]) if original in ids]
     p=[int(fields[rank][col]) for rank in ranks]
     detail.setdefault(cls,{})[arm]={'n':len(ids),'tn':sum(x==0 for x in p),'fp':sum(x==1 for x in p),'recall_negative':(sum(x==0 for x in p)/len(p) if p else None)}
  out[s]={'eligible_rows':len(selected[s]),'negative_rows':sum(counts.values()),'negative_proxy_counts':dict(counts),'dev_seed7301_metrics_by_negative_proxy':detail if s=='dev' else None}
 result={'status':'PASS_LABEL_GENERATION_PROXY_AUDIT','registered_plan':'research/NATLOG_WHIC_LABEL_GENERATION_AUDIT_PREREGISTRATION_001_20261210.md','source_commit':'d3847c4009874017b39680d942755ebfcd0f6965','cross_split_pair_groups_removed':len(overlap),'splits':out,'test_fetched':False,'test_accessed':False,'payload_rows_emitted':False,'origin_recovery':'exact swapped counterpart is a conservative proxy only'}
 print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':main()
