#!/usr/bin/env python3
"""Data-free audit of candidate R81 output grammars with the pinned tokenizer."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from transformers import AutoTokenizer

REVISION = "0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab"
FIXTURES = {
    "qe": {
        "json": '{"type":"qe","evidence":[["copper","true"],["cedar","false"]],"query":["harbor","true"]}',
        "typed_lines": "TYPE qe E copper true E cedar false Q harbor true",
        "compact_delimited": "qe | copper=true ; cedar=false | harbor=true",
        "xml": "<qe><e>copper=true</e><e>cedar=false</e><q>harbor=true</q></qe>",
    },
    "cpt": {
        "json": '{"type":"cpt","child":"harbor","parents":[["copper","true"],["cedar","false"]],"p_true":0.70}',
        "typed_lines": "TYPE cpt CHILD harbor PARENTS copper true cedar false PROB 0.70",
        "compact_delimited": "cpt | harbor | copper=true ; cedar=false | 0.70",
        "xml": "<cpt><child>harbor</child><parent>copper=true</parent><parent>cedar=false</parent><prob>0.70</prob></cpt>",
    },
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="google/flan-t5-small")
    ap.add_argument("--revision", default=REVISION)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    tok = AutoTokenizer.from_pretrained(a.model, revision=a.revision, local_files_only=True)
    reports = []
    for kind, grammars in FIXTURES.items():
        for name, text in grammars.items():
            ids = tok.encode(text, add_special_tokens=False)
            reports.append({"fixture": kind, "grammar": name, "text": text,
                "token_count": len(ids), "unk_count": sum(i == tok.unk_token_id for i in ids),
                "roundtrip_exact": tok.decode(ids, clean_up_tokenization_spaces=False) == text,
                "decoded": tok.decode(ids, clean_up_tokenization_spaces=False)})
    result = {"status":"EXPLORATORY_DATA_FREE_TOKENIZER_AUDIT", "model":a.model,
        "revision":a.revision, "tokenizer_class":type(tok).__name__, "tokenizer_vocab_size":len(tok),
        "fixtures":reports, "limitations":["Two hand-authored strings per grammar only; not a corpus or semantic evaluation.",
        "No model inference, training, corpus access, timing, or grammar selection claim.",
        "A candidate grammar requires new preregistration and independent semantic review before data generation."]}
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True)+"\n")
    print(json.dumps({"status":result["status"], "rows":len(reports),
        "summary":{g:{x["grammar"]:{"tokens":x["token_count"],"unk":x["unk_count"],"roundtrip":x["roundtrip_exact"]}
        for x in reports if x["fixture"]==g} for g in ("qe","cpt")}}, indent=2))
if __name__ == "__main__": main()
