#!/usr/bin/env python3
"""Validate the archived WikiText byte-LM metrics and source hashes without saving text."""
import hashlib,json,math,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/"results/wikitext_byte_lm_20261204"
CACHE=Path("/tmp/legacy_wikitext2_cache")
sys.path.insert(0,str(ROOT))

def digest(path):return "sha256:"+hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    manifest=json.loads((RUN/"manifest.json").read_text());summary=json.loads((RUN/"summary.json").read_text())
    from experiments.wfa_minimal.wikitext_byte_lm import REV,get_data
    assert manifest["dataset_revision"]==REV==summary["dataset_revision"]
    splits,hashes=get_data(CACHE,("train","validation"))
    test_path=CACHE/"test-00000-of-00001.parquet";hashes["test"]=digest(test_path)
    assert hashes==manifest["source_file_sha256"]==summary["source_file_sha256"]
    assert {k:len(v) for k,v in splits.items()}=={"train":600,"validation":60}
    rows=[json.loads(line) for line in (RUN/"per_article_metrics.jsonl").read_text().splitlines()]
    assert len(rows)==60 and [r["article_index"] for r in rows]==list(range(60))
    assert all(set(r)=={"article_index","utf8_bytes","wfa_bits_per_byte","ngram_bits_per_byte"} for r in rows)
    assert all(r["utf8_bytes"]>0 and math.isfinite(r["wfa_bits_per_byte"]) and math.isfinite(r["ngram_bits_per_byte"]) for r in rows)
    deltas=np.array([r["wfa_bits_per_byte"]-r["ngram_bits_per_byte"] for r in rows])
    rng=np.random.default_rng(20261204);boots=np.mean(deltas[rng.integers(0,len(deltas),(10000,len(deltas)))],axis=1);ci=np.quantile(boots,[.025,.975])
    assert np.allclose(ci,summary["paired_article_bootstrap_95_ci"],rtol=0,atol=1e-12)
    mean_delta=float(deltas.mean());sizes=np.array([r["utf8_bytes"] for r in rows]);weighted_delta=float(np.average(deltas,weights=sizes))
    assert math.isclose(mean_delta,summary["test_difference_wfa_minus_ngram_bpb"],rel_tol=0,abs_tol=1e-12)
    assert math.isclose(weighted_delta,summary["aggregate_test_difference_wfa_minus_ngram_bpb"],rel_tol=0,abs_tol=1e-12)
    assert math.isclose(2**summary["test_wfa_bpb"],19.02737635755533,rel_tol=1e-12)
    assert math.isclose(2**summary["test_ngram_bpb"],4.266581164854585,rel_tol=1e-12)
    assert ci[0]>.10 and summary["status"]=="FAIL"
    assert summary["wfa_speedup_over_ngram"]>=2 and summary["serialized_model_bytes"]["wfa"]<=summary["serialized_model_bytes"]["ngram"]
    assert summary["inference_process_peak_rss_kib"]["wfa"]<=summary["inference_process_peak_rss_kib"]["ngram"]
    assert summary["wfa_probability_valid"]["valid"]
    result={"status":"PASS","meaning":"source hashes, article counts, numeric-only per-article archive, bootstrap, resource criterion and FAIL decision agree; this is an archive verifier, not a refit",
            "study_status":summary["status"],"train_validation_article_counts":{k:len(v) for k,v in splits.items()},"test_articles":len(rows),
            "paired_article_bootstrap_95_ci":ci.tolist(),"wfa_bpb":summary["test_wfa_bpb"],"ngram_bpb":summary["test_ngram_bpb"],
            "wfa_perplexity":2**summary["test_wfa_bpb"],"ngram_perplexity":2**summary["test_ngram_bpb"]}
    (RUN/"verification.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
