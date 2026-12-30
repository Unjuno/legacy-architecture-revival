#!/usr/bin/env python3
"""Verify the PG-19 numeric archive and cached source hashes; does not refit."""
import argparse, hashlib, json, math, sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
REV="4d28bd77e66947ad3835cf78ed7aaeb4dd87ad8b"
EXPECTED={"train":(28602,"145b5f0896cc2fff3231222874a0f324ee04559144ecf25a873d294eb161719c"),"validation":(50,"e66d9f76a39a7a73a62270e98395c9532d306ecd2b7a10ae4098dcdd133d179b"),"test":(100,"c84c08139695f3312df83239a1a41e7b9cde1baf7c08bfcf230ae09eaaf18d8c")}
CAP=16*1024*1024; MARGIN=64*1024; PREFIX="legacy-architecture-revival/pg19/train-v1/"

def digest(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""):h.update(b)
    return h.hexdigest()

def close(a,b,tol=1e-12):assert math.isclose(a,b,rel_tol=0,abs_tol=tol),(a,b)

def main():
    p=argparse.ArgumentParser();p.add_argument("--cache",default="/tmp/legacy_pg19_cache");p.add_argument("--run",default="results/pg19_byte_lm_20261204");a=p.parse_args();cache=Path(a.cache);run=Path(a.run)
    m=json.loads((run/"manifest.json").read_text());src=json.loads((run/"source_manifest.json").read_text());sel=json.loads((run/"selection.json").read_text());s=json.loads((run/"summary.json").read_text())
    assert m["dataset_revision"]==src["dataset_revision"]==REV
    runner=ROOT/"experiments/wfa_minimal/pg19_byte_lm.py";shared=ROOT/"experiments/wfa_minimal/wikitext_byte_lm.py";csrc=shared.with_name("probabilistic_wfa_lm.c")
    assert digest(runner)==m["runner_sha256"] and digest(shared)==m["wikitext_runner_sha256"] and digest(csrc)==m["c_source_sha256"]
    manifest_paths={}
    for split,(count,sha) in EXPECTED.items():
        path=cache/"manifests"/f"{split}_files.txt";assert digest(path)==sha
        files=path.read_text().splitlines();assert len(files)==count and len(set(files))==count;manifest_paths[split]=files
    for group in ("selected_train_books","validation_books","test_books"):
        for rel,v in src[group].items():
            path=cache/"books"/rel;assert path.is_file() and digest(path)==v["sha256"] and path.stat().st_size==v["bytes"]
    ranked=sorted(manifest_paths["train"],key=lambda x:(hashlib.sha256((PREFIX+x).encode()).hexdigest(),x));total=0;chosen=[];seen=0
    for rel in ranked:
        path=cache/"books"/rel
        assert path.is_file(),f"missing ranked prefix asset {rel}"
        seen+=1;size=path.stat().st_size
        if total+size<=CAP:
            chosen.append(rel);total+=size
            if CAP-total<MARGIN:break
    assert list(src["selected_train_books"])==sorted(chosen)
    assert total==m["selected_train_bytes"]<=CAP and len(chosen)==m["selected_train_book_count"]
    assert len(src["validation_books"])==50 and len(src["test_books"])==100
    assert m["train_stop_margin"]==MARGIN and m["train_byte_cap"]==CAP
    rows=[json.loads(x) for x in (run/"per_book_metrics.jsonl").read_text().splitlines()]
    assert len(rows)==100 and [r["book_index"] for r in rows]==list(range(100))
    assert all(set(r)=={"book_index","utf8_bytes","wfa_bits_per_byte","ngram_bits_per_byte"} for r in rows)
    assert all(r["utf8_bytes"]>0 and math.isfinite(r["wfa_bits_per_byte"]) and math.isfinite(r["ngram_bits_per_byte"]) for r in rows)
    d=np.array([r["wfa_bits_per_byte"]-r["ngram_bits_per_byte"] for r in rows]);lens=np.array([r["utf8_bytes"] for r in rows])
    rng=np.random.default_rng(20261205);boots=np.mean(d[rng.integers(0,len(d),(10000,len(d)))],axis=1);ci=np.quantile(boots,[.025,.975])
    assert np.allclose(ci,s["paired_book_bootstrap_95_ci"],rtol=0,atol=1e-12)
    close(float(d.mean()),s["mean_paired_book_difference_wfa_minus_ngram_bpb"])
    close(float(np.average(d,weights=lens)),s["byte_weighted_difference_wfa_minus_ngram_bpb"])
    close(float(np.dot([r["wfa_bits_per_byte"] for r in rows],lens)/lens.sum()),s["test_wfa_bpb"])
    close(float(np.dot([r["ngram_bits_per_byte"] for r in rows],lens)/lens.sum()),s["test_ngram_bpb"])
    close(float(lens.sum()),s["test_utf8_bytes"])
    cuts=np.quantile(lens,[1/3,2/3]);expected=[]
    for name,mask in (("shortest_tercile",lens<=cuts[0]),("middle_tercile",(lens>cuts[0])&(lens<=cuts[1])),("longest_tercile",lens>cuts[1])):
        ix=np.flatnonzero(mask);expected.append({"label":name,"book_count":int(len(ix)),"mean_wfa_minus_ngram_bpb":float(d[ix].mean())})
    assert [x["label"] for x in expected]==[x["label"] for x in s["book_length_terciles"]]
    assert [x["book_count"] for x in expected]==[x["book_count"] for x in s["book_length_terciles"]]
    for x,y in zip(expected,s["book_length_terciles"]):close(x["mean_wfa_minus_ngram_bpb"],y["mean_wfa_minus_ngram_bpb"])
    ratio=s["throughput_bytes_per_second"]["wfa"]/s["throughput_bytes_per_second"]["ngram"];close(ratio,s["wfa_speedup_over_ngram"])
    expected_status="FAIL" if ci[0]>.10 or ratio<=1 else ("PASS" if ci[1]<=.10 and ratio>=2 and s["serialized_model_bytes"]["wfa"]<=s["serialized_model_bytes"]["ngram"] and s["inference_process_peak_rss_kib"]["wfa"]<=s["inference_process_peak_rss_kib"]["ngram"] else "UNCERTAIN")
    assert expected_status==s["status"]=="FAIL" and ci[0]>.10
    assert s["inference_process_peak_rss_kib"]["wfa"]==s["inference_process_peak_rss_kib"]["ngram"]
    result={"archive_verification":"PASS","study_outcome":"FAIL","meaning":"source hashes, deterministic train selection, 100 numeric per-book outputs, paired bootstrap, aggregations, length strata, resource ratio and registered decision agree; no refit or new predictions generated","train_manifest_prefix_checked":seen,"selected_train_books":len(chosen),"selected_train_bytes":total,"validation_books":50,"test_books":100,"test_bytes":int(lens.sum()),"paired_book_bootstrap_95_ci":ci.tolist(),"wfa_bpb":s["test_wfa_bpb"],"ngram_bpb":s["test_ngram_bpb"],"speedup":ratio}
    (run/"verification.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n");print(json.dumps(result,indent=2))
if __name__=="__main__":main()
