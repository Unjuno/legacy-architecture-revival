#!/usr/bin/env python3
"""Data-free R82 tokenizer compatibility check for the compact typed grammar."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from transformers import AutoTokenizer


EXAMPLES = (
    "type:qe; evidence:none; query:summit=true",
    "type:qe; evidence:cloud=false,root=true; query:summit=true",
    "type:cpt; child:summit; parents:none; p:true=0.80",
    "type:cpt; child:summit; parents:cloud=false,root=true; p:true=0.80",
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-dir", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()

    tokenizer = AutoTokenizer.from_pretrained(args.model_dir, local_files_only=True)
    records = []
    for text in EXAMPLES:
        ids = tokenizer(text, return_tensors="pt")["input_ids"][0].tolist()
        decoded = tokenizer.decode(ids, skip_special_tokens=True)
        has_unk = tokenizer.unk_token_id in ids
        records.append({
            "text": text,
            "text_sha256": hashlib.sha256(text.encode()).hexdigest(),
            "token_ids": ids,
            "tokens": tokenizer.convert_ids_to_tokens(ids),
            "decoded": decoded,
            "contains_unknown_token": has_unk,
            "exact_round_trip": decoded == text,
        })
    result = {
        "study": "R82 data-free typed-record tokenizer preflight",
        "stage": "MECHANICS_ONLY_NO_CORPUS_OR_MODEL_FIT",
        "tokenizer_class": type(tokenizer).__name__,
        "tokenizer_vocab_size": len(tokenizer),
        "unknown_token": tokenizer.unk_token,
        "examples": records,
        "pass": all(r["exact_round_trip"] and not r["contains_unknown_token"] for r in records),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"pass": result["pass"], "examples": len(records), "output": str(args.output)}))
    if not result["pass"]:
        raise SystemExit("TOKENIZER_PREFLIGHT_FAIL")


if __name__ == "__main__":
    main()
