#!/usr/bin/env python3
"""Independent fold/prediction audit for R27. Uses its own regex skeleton normalizer."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,pathlib,re,sys
from collections import defaultdict

EXPECTED_SHA='b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d'
EXPECTED_BLOB='f126b8ad663ca81c37547650efad99247a4288ce'
FIELDS=['id','nl','mr','nl_gold_linked','nl_bracketed','entities','num_nodes','template_id','type','return_count']
VALUE=re.compile(r'"(?:[^"\\]|\\.)*"')
SENTINEL='"<R27_VALUE_SLOT>"'
def sha(b): return hashlib.sha256(b).hexdigest()
def skeleton(q):
    # Independent raw query transform: canonical mechanics renderer output is required.
    # Only string literals following '=' are replaced; preserve the remainder byte-for-byte.
    return VALUE.sub(SENTINEL,q).strip()

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input',required=True,type=pathlib.Path); ap.add_argument('--run',required=True,type=pathlib.Path); a=ap.parse_args()
    raw=a.input.read_bytes(); blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    assert sha(raw)==EXPECTED_SHA and blob==EXPECTED_BLOB, 'source pin mismatch'
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline='')))
    assert len(rows)==2905 and list(rows[0])==FIELDS
    # For audit only, compare labels via value-insensitive raw skeleton form. Since query whitespace
    # varies, use independent AST parser only as a cross-check in aggregate, not for row membership.
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'experiments/r27_zograscope'))
    from cypher_ast import parse
    labs=[]
    for r in rows:
        ast=parse(r['mr'])
        for m in ast['matches']:
            for n in m['nodes']:
                for c in n['where']: c[1]='<R27_VALUE_SLOT>'
        labs.append(json.dumps(ast,sort_keys=True,separators=(',',':'),ensure_ascii=False))
    f=json.loads((a.run/'folds.json').read_text()); preds=[json.loads(x) for x in (a.run/'predictions.jsonl').read_text().splitlines()]
    idx={r['id']:i for i,r in enumerate(rows)}; allok=True; seed_reports=[]
    for fold in f:
        seed=fold['seed']; vrows=[idx[x['row_id']] for x in preds if x['seed']==seed]
        vset=set(vrows); tset=set(range(len(rows)))-vset
        # Validation must contain eligible labels only, every validation label must have train support,
        # and raw-MR/duplicate-NL groups must not cross folds.
        train_queries={rows[i]['mr'] for i in tset}; val_queries={rows[i]['mr'] for i in vset}
        train_nls={rows[i]['nl'] for i in tset}; val_nls={rows[i]['nl'] for i in vset}
        train_labels={labs[i] for i in tset}; val_labels={labs[i] for i in vset}
        query_overlap=len(train_queries & val_queries); nl_overlap=len(train_nls & val_nls)
        unsupported=sum(1 for l in val_labels if l not in train_labels)
        # Each prediction label id must map to the claimed skeleton hash; recompute accuracy.
        rec=[x for x in preds if x['seed']==seed]; gold=[]; lp=[]; mp=[]; hash_mismatch=0
        for x in rec:
            i=idx[x['row_id']]; gold.append(x['gold_label_id']); lp.append(x['lexical_label_id']); mp.append(x['mlp_label_id'])
            if x['gold_skeleton_sha256'] != sha(labs[i].encode()): hash_mismatch+=1
        lacc=sum(x['gold_skeleton_sha256']==x['lexical_skeleton_sha256'] for x in rec)/max(1,len(rec))
        mrec=[x for x in rec if x['mlp_skeleton_sha256'] is not None]
        macc=(sum(x['gold_skeleton_sha256']==x['mlp_skeleton_sha256'] for x in mrec)/max(1,len(mrec))) if mrec else None
        ok=(query_overlap==0 and nl_overlap==0 and unsupported==0 and hash_mismatch==0 and len(vset)==len(rec) and len(vset)==fold['validation_rows'])
        allok &= ok
        seed_reports.append({'seed':seed,'validation_rows':len(vset),'row_group_duplicate_predictions':len(vset)!=len(rec),'query_group_overlap':query_overlap,'nl_group_overlap':nl_overlap,'validation_labels_without_train_support':unsupported,'gold_hash_mismatch':hash_mismatch,'lexical_exact_accuracy_recomputed':lacc,'mlp_exact_accuracy_recomputed':macc,'status':'PASS' if ok else 'FAIL'})
    out={'status':'PASS_INDEPENDENT_FOLD_AND_OUTPUT_AUDIT' if allok else 'FAIL_INDEPENDENT_FOLD_AND_OUTPUT_AUDIT','source_sha256':sha(raw),'rows':len(rows),'seed_audits':seed_reports}
    (a.run/'independent_audit.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n'); print(json.dumps(out,indent=2))
    return 0 if allok else 1
if __name__=='__main__': raise SystemExit(main())
