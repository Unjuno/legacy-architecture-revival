#!/usr/bin/env python3
"""Fit-only lexical overlap audit for QUITE target predicate names.

This intentionally reads only the already-used R80 fit JSONL. It reports token
co-occurrence between target predicate names (underscores as word separators)
and the paired input sentence. It does not inspect or reuse development data,
fit models, or claim semantic/equivalence coverage.
"""
from __future__ import annotations
import argparse, collections, hashlib, json, re
from pathlib import Path

PREDICATE_RE=re.compile(r"(?<![A-Za-z0-9_])([a-z][A-Za-z0-9_]*)\s*\(")
WORD_RE=re.compile(r"[a-z]+")
RESERVED={"evidence","query"}

def sha(path:Path)->str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1<<20),b""):
            h.update(block)
    return h.hexdigest()

def simple_lemma(word:str)->str:
    if len(word)>4 and word.endswith("ies"): return word[:-3]+"y"
    if len(word)>4 and word.endswith("ing"): return word[:-3]
    if len(word)>3 and word.endswith("s") and not word.endswith("ss"): return word[:-1]
    return word

def main()->int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--train-jsonl",type=Path,default=Path("results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl"))
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    train=args.train_jsonl.resolve(strict=True)
    if not train.is_file(): raise ValueError("fit input must be a file")
    accum=collections.defaultdict(lambda:collections.Counter())
    shapes=collections.defaultdict(collections.Counter)
    total_rows=0
    for line_no,line in enumerate(train.read_text(encoding="utf-8").splitlines(),1):
        if not line: continue
        row=json.loads(line)
        if row.get("split")!="train": raise ValueError(f"non-train record at line {line_no}")
        if row.get("group") not in {"ALARM","ASIA","CHILD","INSURANCE","MUNIN"}:
            raise ValueError(f"unexpected source group at line {line_no}")
        total_rows+=1
        shape=shapes[row["kind"]]; target=row["target"]
        clauses=target.count("::")
        shape["rows"]+=1; shape["conditional_rows"]+=int(":-" in target)
        shape["negation_rows"]+=int("not " in target); shape["multi_clause_rows"]+=int(clauses>1)
        shape["max_clauses_per_target"]=max(shape["max_clauses_per_target"],clauses)
        shape["max_target_chars"]=max(shape["max_target_chars"],len(target))
        if row["kind"]=="qe":
            ec=target.count("evidence("); qc=target.count("query(")
            shape["qe_rows_with_one_query"]+=int(qc==1); shape["total_evidence_facts"]+=ec
            shape["max_evidence_facts"] = max(shape["max_evidence_facts"],ec)
        key=(row["group"],row["kind"])
        sentence_words=WORD_RE.findall(row["input"].lower())
        exact=set(sentence_words); lemmas={simple_lemma(w) for w in sentence_words}
        symbols=sorted({m.group(1).lower() for m in PREDICATE_RE.finditer(row["target"])}-RESERVED)
        for symbol in symbols:
            words=[w for w in symbol.split("_") if w and not w.isdigit()]
            if not words: continue
            c=accum[key]; c["predicate_row_occurrences"]+=1
            c["all_components_exact"]+=int(all(w in exact for w in words))
            c["any_component_exact"]+=int(any(w in exact for w in words))
            c["all_components_simple_lemma"]+=int(all(simple_lemma(w) in lemmas for w in words))
            c["any_component_simple_lemma"]+=int(any(simple_lemma(w) in lemmas for w in words))
    groups={}
    for (group,kind),c in sorted(accum.items()):
        n=c["predicate_row_occurrences"]
        groups.setdefault(group,{})[kind]={"predicate_row_occurrences":n,
          **{k:{"count":c[k],"rate":c[k]/n if n else None} for k in c if k!="predicate_row_occurrences"}}
    combined={}
    for kind in sorted({k for x in groups.values() for k in x}):
        counters=[accum[key] for key in accum if key[1]==kind]
        n=sum(c["predicate_row_occurrences"] for c in counters)
        combined[kind]={"predicate_row_occurrences":n,
          **{metric:{"count":sum(c[metric] for c in counters),"rate":sum(c[metric] for c in counters)/n if n else None}
             for metric in ("all_components_exact","any_component_exact","all_components_simple_lemma","any_component_simple_lemma")}}
    result={"status":"FIT_ONLY_DESCRIPTIVE","fit_rows":total_rows,
      "source_sha256":sha(train),"source_path":str(train),
      "predicate_pattern":"(?<![A-Za-z0-9_])([a-z][A-Za-z0-9_]*)\\s*\\(",
      "normalization":"Split target predicate atoms on underscores; compare component tokens to paired input; simple plural/-ing heuristic reported separately; exclude reserved evidence/query wrappers; unique predicate symbols per row.",
      "groups":groups,"combined_by_kind":combined,
      "target_shape_by_kind":{kind:dict(c) for kind,c in sorted(shapes.items())},
      "limits":["Token co-occurrence is not semantic alignment or proof that a model can canonicalize a symbol.","No development, confirmation, test, model, or prediction files were opened.","No data-dependent model or threshold choice is authorized by this descriptive fit-only audit."]}
    out=args.output.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"status":result["status"],"fit_rows":total_rows,"combined_by_kind":combined},sort_keys=True))
    return 0
if __name__=="__main__": raise SystemExit(main())
