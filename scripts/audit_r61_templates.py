#!/usr/bin/env python3
"""Pre-data integrity and exact-overlap audit for the frozen R61 templates."""
import argparse, hashlib, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def flattened(obj):
    out=[]
    for relation, forms in obj['templates'].items():
        for i, text in enumerate(forms): out.append((relation, i, text))
    return out
def norm(text):
    return ' '.join(re.sub(r'\{(?:head|tail|a|b)\}', 'ENTITY', text.casefold()).replace("'",' ').split()).strip(' .')
def audit(current, prior_paths):
    now=flattened(current); norms=[norm(x[2]) for x in now]
    if len(now)!=48 or len(set(norms))!=48: raise ValueError('expected 48 unique R61 templates')
    if any(set(re.findall(r'\{[^{}]+\}', t)) != {'{head}','{tail}'} for _,_,t in now): raise ValueError('placeholder mismatch')
    split=current['split_template_ids']
    if split != {'train':[0,1,2,3,4,5],'development':[6,7],'confirmation':[8,9,10,11]}: raise ValueError('split assignment changed')
    reports=[]
    for path in prior_paths:
        prior=json.loads(path.read_text()); old={norm(t) for _,_,t in flattened(prior)}
        overlap=sorted(set(norms)&old)
        reports.append({'path':str(path.relative_to(ROOT)),'sha256':digest(path),'exact_normalized_template_overlaps':len(overlap),'overlap_hashes':[hashlib.sha256(x.encode()).hexdigest() for x in overlap]})
        if overlap: raise ValueError(f'exact overlap with {path}: {len(overlap)}')
    return {'status':'PASS_PRE_DATA_TEMPLATE_AUDIT','template_manifest_sha256':digest(ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json'),'template_count':len(now),'counts_by_relation':{r:len(ts) for r,ts in current['templates'].items()},'split_template_ids':split,'prior_manifest_audits':reports,'data_generated':False,'confirmation_data_accessed':False}
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    curp=ROOT/'experiments/r61_faustus_transfer/template_manifest_v1.json'
    prior=[ROOT/'experiments/r18_minilm_h1/template_manifest_v1.json',ROOT/'experiments/faustus_r19/template_manifest_v1.json']
    out=audit(json.loads(curp.read_text()),prior);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
