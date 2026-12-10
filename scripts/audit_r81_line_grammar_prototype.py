#!/usr/bin/env python3
"""Exhaustively audit a finite, data-free prototype of the proposed R81 line IR."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import sys
from transformers import AutoTokenizer
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.r81_typed_ir.line_grammar_prototype import encode_ir, decode_target, enumerate_ir

REVISION = "0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab"
ALIASES = ("copper", "cedar", "harbor", "comet")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="google/flan-t5-small")
    ap.add_argument("--revision", default=REVISION)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    tok = AutoTokenizer.from_pretrained(args.model, revision=args.revision, local_files_only=True)
    rows, errors, maxima = [], [], {"tokens":0}
    counts = {"qe":0,"cpt":0}
    for ir in enumerate_ir(ALIASES):
        kind=ir["type"]; counts[kind]+=1
        target=encode_ir(ir)
        try:
            decoded=decode_target(target,ALIASES)
        except Exception as e:
            errors.append({"ir":ir,"stage":"parser","error":str(e)}); continue
        if decoded != ir:
            errors.append({"ir":ir,"stage":"semantic_roundtrip","decoded":decoded})
        ids=tok.encode(target,add_special_tokens=False)
        decoded_text=tok.decode(ids,clean_up_tokenization_spaces=False)
        unk=sum(i==tok.unk_token_id for i in ids)
        if unk or decoded_text != target:
            errors.append({"ir":ir,"stage":"tokenizer_roundtrip","unk_count":unk,"decoded":decoded_text})
        maxima["tokens"]=max(maxima["tokens"],len(ids))
        rows.append({"kind":kind,"target":target,"tokens":len(ids),"unk_count":unk})
    # Fail-closed parser probes; these must all be rejected.
    bad = ["QE EVID copper true ASK copper true END",
           "QE EVID copper maybe ASK cedar true END",
           "QE EVID harbor true copper false ASK comet true END",
           "CPT CHILD copper PARENTS copper true TRUEPROB 0.70 END",
           "CPT CHILD comet PARENTS harbor true copper false TRUEPROB 0.70 END",
           "CPT CHILD copper PARENTS TRUEPROB 0.70 END",
           "CPT CHILD copper PARENTS NONE TRUEPROB 0.55 END",
           "CPT CHILD copper PARENTS NONE TRUEPROB 0.70"]
    malformed_rejected=0
    for target in bad:
        try: decode_target(target,ALIASES)
        except ValueError: malformed_rejected+=1
        else: errors.append({"stage":"negative_parser_probe","target":target})
    result={"status":"PASS_DATA_FREE_MECHANICS" if not errors and malformed_rejected==len(bad) else "FAIL",
        "model":args.model,"revision":args.revision,"tokenizer_class":type(tok).__name__,
        "aliases":list(ALIASES),"enumerated_ir_count":len(rows),"counts_by_type":counts,
        "max_token_length":maxima["tokens"],"all_tokenizer_roundtrips_exact":not any(e["stage"]=="tokenizer_roundtrip" for e in errors),
        "malformed_rejected":malformed_rejected,"malformed_total":len(bad),"errors":errors,
        "limitations":["Finite synthetic exhaustive domain over four aliases, two states, at most two parents, and eight frozen probabilities.",
            "Does not assess learned decoding, language understanding, full corpus generation, or H1/H2/H3.",
            "Independent semantic review and a new preregistration remain required before any data generation."]}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False,sort_keys=True)+"\n")
    print(json.dumps({k:result[k] for k in ("status","enumerated_ir_count","counts_by_type","max_token_length","malformed_rejected","errors")},indent=2))
if __name__=="__main__": main()
