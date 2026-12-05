#!/usr/bin/env python3
"""Stage-gated R61 story generator; confirmation requires a frozen dev gate."""
from __future__ import annotations
import argparse, hashlib, json, random, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
TMPL=ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json'
REL=['parent_of','part_of','located_in','works_for']
TRAIN_SEEDS=[20261213]
DEV_SEEDS=list(range(20261214,20261220))
CONFIRM_SEEDS=list(range(20261220,20261240))
class Names:
 def __init__(self,rng,used): self.rng=rng;self.used=used
 def make(self):
  starts=['br','cl','dr','fl','gr','pl','st','tr','v','z']; vowels=['a','e','i','o','u']; ends=['n','m','r','s','t','v','x','z']
  while True:
   x='qv'+self.rng.choice(starts)+self.rng.choice(vowels)+self.rng.choice(starts)+self.rng.choice(ends)+str(self.rng.randrange(1000,10000))
   if x not in self.used:self.used.add(x);return x
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def story(rng,names,templates,sid,ids):
 npath=rng.randint(2,4); nf=rng.randint(max(4,npath),8); chain=[names.make() for _ in range(npath+1)]; facts=[]; seq=[]
 for i in range(npath):
  rel=rng.choice(REL);ti=rng.choice(ids);h,t=chain[i],chain[i+1];seq.append(rel)
  facts.append({'fact_id':f'{sid}-f{i:02d}','head':h,'tail':t,'relation':rel,'template_id':ti,'text':templates[rel][ti].format(head=h,tail=t)})
 for j in range(nf-npath):
  rel=rng.choice(REL);ti=rng.choice(ids);h,t=names.make(),names.make()
  facts.append({'fact_id':f'{sid}-f{npath+j:02d}','head':h,'tail':t,'relation':rel,'template_id':ti,'text':templates[rel][ti].format(head=h,tail=t)})
 rng.shuffle(facts);qneg=names.make()
 qs=[{'query_id':sid+'-qpos','relations':seq,'start':chain[0],'target':chain[-1],'answer':True},{'query_id':sid+'-qneg','relations':seq,'start':chain[0],'target':qneg,'answer':False}]
 return {'story_id':sid,'facts':facts,'queries':qs}
def split(count,seeds,templates,ids,label,used):
 out=[];each=count//len(seeds)
 if count%len(seeds): raise ValueError('count not divisible by seed count')
 for seed in seeds:
  rng=random.Random(seed);names=Names(rng,used)
  for i in range(each):out.append(story(rng,names,templates,f'{label}-s{seed}-i{i:04d}',ids))
 return out
def write(path,rows):path.write_text(''.join(json.dumps(x,sort_keys=True,ensure_ascii=False)+'\n' for x in rows))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['development','confirmation'],required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--dev-gate',type=Path);a=ap.parse_args()
 doc=json.loads(TMPL.read_text());tt=doc['templates'];used=set();a.out.mkdir(parents=True,exist_ok=True)
 existing=list(a.out.iterdir())
 if a.stage=='development':
  if existing:raise SystemExit('REFUSE_NONEMPTY_OUTPUT')
  rows={'train':split(6000,TRAIN_SEEDS,tt,doc['split_template_ids']['train'],'train',used),'development':split(600,DEV_SEEDS,tt,doc['split_template_ids']['development'],'dev',used)}
  files={}
  for name,rs in rows.items():
   p=a.out/f'{name}.jsonl';write(p,rs);files[p.name]={'rows':len(rs),'bytes':p.stat().st_size,'sha256':sha(p)}
  m={'protocol':'R61 fresh FAUSTUS-style relation transfer','stage':'DEVELOPMENT_ONLY','template_manifest_sha256':sha(TMPL),'generator_sha256':sha(Path(__file__).resolve()),'splits':files,'seeds':{'train':TRAIN_SEEDS,'development':DEV_SEEDS},'confirmation_created':False}
  (a.out/'data_manifest.json').write_text(json.dumps(m,indent=2,sort_keys=True)+'\n')
 else:
  if a.dev_gate is None:raise SystemExit('--dev-gate required for confirmation stage')
  gate=json.loads(a.dev_gate.read_text());manifest=a.out/'data_manifest.json'
  if not manifest.is_file():raise SystemExit('development manifest missing')
  dm=json.loads(manifest.read_text())
  expected={'decision':'PASS_R61_DEV_ADEQUACY','template_manifest_sha256':sha(TMPL),'generator_sha256':sha(Path(__file__).resolve()),'development_manifest_sha256':sha(manifest)}
  if any(gate.get(k)!=v for k,v in expected.items()):raise SystemExit('development gate mismatch')
  if (a.out/'confirmation.jsonl').exists():raise SystemExit('confirmation already exists; preserve prior attempt')
  for nm in ('train.jsonl','development.jsonl'):
   for row in (json.loads(z) for z in (a.out/nm).read_text().splitlines() if z):
    used.update(f[k] for f in row['facts'] for k in ('head','tail'))
    used.update(q[k] for q in row['queries'] for k in ('start','target'))
  rs=split(2000,CONFIRM_SEEDS,tt,doc['split_template_ids']['confirmation'],'confirm',used);p=a.out/'confirmation.jsonl';write(p,rs)
  dm['stage']='CONFIRMATION_CREATED';dm['confirmation_created']=True;dm['confirmation']={'rows':len(rs),'bytes':p.stat().st_size,'sha256':sha(p),'seeds':CONFIRM_SEEDS};manifest.write_text(json.dumps(dm,indent=2,sort_keys=True)+'\n')
  print(json.dumps({'confirmation_rows':len(rs),'sha256':sha(p),'status':'SEALED_UNSCORED'}));return
 print(json.dumps({'stage':'DEVELOPMENT_ONLY','files':files,'status':'READY_FOR_DEV_SCREEN'}))
if __name__=='__main__':main()
