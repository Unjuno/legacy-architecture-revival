#!/usr/bin/env python3
"""Metadata-only profile of the official ZOGRASCOPE train CSV.

The script intentionally records aggregate structure only; it never writes
natural-language questions or Cypher examples. Pass the exact upstream file.
"""
from __future__ import annotations
import argparse, collections, csv, hashlib, json, pathlib, re, sys, io

EXPECTED_SHA256 = "b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d"
EXPECTED_GIT_BLOB = "f126b8ad663ca81c37547650efad99247a4288ce"
EXPECTED_FIELDS = ["id", "nl", "mr", "nl_gold_linked", "nl_bracketed", "entities", "num_nodes", "template_id", "type", "return_count"]

def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True,type=pathlib.Path)
    ap.add_argument("--output",required=True,type=pathlib.Path)
    ap.add_argument("--source-commit",default="b2f91718b1324fdf8c759131d0d7c47c0eb33373")
    a=ap.parse_args()
    raw=a.input.read_bytes(); sha=hashlib.sha256(raw).hexdigest()
    if sha != EXPECTED_SHA256:
        raise SystemExit(f"SHA256_MISMATCH expected={EXPECTED_SHA256} got={sha}")
    # Git blob identifier can be validated without a Git installation.
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if blob != EXPECTED_GIT_BLOB:
        raise SystemExit(f"GIT_BLOB_MISMATCH expected={EXPECTED_GIT_BLOB} got={blob}")
    text=raw.decode("utf-8-sig")
    rows=list(csv.DictReader(io.StringIO(text)))
    if not rows or list(rows[0]) != EXPECTED_FIELDS: raise SystemExit("CSV_SCHEMA_MISMATCH")
    def counts(key): return dict(sorted(collections.Counter(r[key] for r in rows).items(),key=lambda kv:(int(kv[0]) if kv[0].isdigit() else kv[0])))
    templ=collections.defaultdict(set)
    node_counts=collections.Counter()
    match_counts=collections.Counter()
    edge_counts=collections.Counter()
    node_mismatch=0
    for r in rows:
        templ[r["template_id"]].add(r["mr"])
        n_nodes=len(set(re.findall(r"\((x\d+):",r["mr"])))
        node_counts[str(n_nodes)]+=1
        node_mismatch += (n_nodes != int(r["num_nodes"]))
        match_counts[str(r["mr"].upper().count("MATCH "))]+=1
        edge_counts[str(len(re.findall(r"\)-\[:[^]]+\]-\(",r["mr"])))]+=1
    out={"status":"TRAIN_METADATA_PROFILE_ONLY","source":{"repository":"https://github.com/interact-erc/ZOGRASCOPE","commit":a.source_commit,"path":"data/zograscope_train_v1.csv","url":f"https://raw.githubusercontent.com/interact-erc/ZOGRASCOPE/{a.source_commit}/data/zograscope_train_v1.csv","bytes":len(raw),"sha256":sha,"git_blob":blob,"fields":EXPECTED_FIELDS},"access_boundary":{"train_rows_read":len(rows),"validation_accessed":False,"iid_test_accessed":False,"compositional_test_accessed":False,"length_test_accessed":False,"graph_dump_accessed":False,"raw_examples_archived":False},"profile":{"unique_ids":len({r["id"] for r in rows}),"unique_nl":len({r["nl"] for r in rows}),"duplicate_nl_rows":len(rows)-len({r["nl"] for r in rows}),"unique_mr":len({r["mr"] for r in rows}),"duplicate_mr_rows":len(rows)-len({r["mr"] for r in rows}),"unique_templates":len(templ),"templates_with_multiple_cypher_strings":sum(len(v)>1 for v in templ.values()),"max_cypher_strings_per_template":max(map(len,templ.values())),"reported_node_count_distribution":counts("num_nodes"),"unique_node_count_distribution":dict(sorted(node_counts.items(),key=lambda kv:int(kv[0]))),"unique_node_vs_reported_node_mismatches":node_mismatch,"match_clause_distribution":dict(sorted(match_counts.items(),key=lambda kv:int(kv[0]))),"relationship_edge_count_distribution":dict(sorted(edge_counts.items(),key=lambda kv:int(kv[0]))),"query_type_distribution":counts("type"),"return_count_distribution":counts("return_count")}}
    a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(json.dumps(out,indent=2,sort_keys=True))
    return 0
if __name__=="__main__": sys.exit(main())
