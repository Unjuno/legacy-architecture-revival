#!/usr/bin/env python3
"""Data-free R82 tokenizer compatibility check for the compact typed grammar."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from transformers import AutoTokenizer


ALIAS_BANK = (
    ("granite", "marble", "quartz", "shale", "basalt", "gypsum", "mica", "slate"),
    ("falcon", "raven", "sparrow", "robin", "heron", "badger", "otter", "rabbit"),
    ("valve", "lever", "pulley", "piston", "gasket", "hinge", "socket", "spring"),
    ("orchid", "tulip", "daisy", "violet", "poppy", "clover", "iris", "peony"),
)
BASE_EXAMPLES = (
    "type:qe; evidence:none; query:summit=true",
    "type:qe; evidence:cloud=false,root=true; query:summit=true",
    "type:cpt; child:summit; parents:none; p:true=0.80",
    "type:cpt; child:summit; parents:cloud=false,root=true; p:true=0.80",
)
FIT_CPT_TEMPLATES = (
    "The true probability for {child} is {p} when {conditions}.",
    "When {conditions}, {child} is true with probability {p}.",
    "For {child} under {conditions}, the probability of true is {p}.",
    "Assign {child} probability {p} of being true if {conditions}.",
    "If {conditions}, the chance of {child} being true equals {p}.",
    "With {conditions}, true({child}) has probability {p}.",
    "Observed state {conditions} gives {child} a true likelihood of {p}.",
    "Set the likelihood for {child}=true to {p} given {conditions}.",
)
FIT_Q_TEMPLATES = (
    "{evidence} Give P({query}=true).",
    "{evidence} Is {query} true, and with what probability?",
    "Compute the chance that {query} is true after {evidence}.",
    "Find the posterior probability of true {query} from {evidence}.",
    "{evidence} What posterior probability should be assigned to {query}=true?",
    "Using {evidence}, estimate P({query}=true).",
    "Report how likely {query} is true given {evidence}.",
    "Calculate the probability of true {query} conditional on {evidence}.",
)
DEV_CPT_TEMPLATES = (
    "For {conditions}, assess the probability that {child} is true: {p}.",
    "The chance assigned to true {child}, given {conditions}, equals {p}.",
)
DEV_Q_TEMPLATES = (
    "Condition on {evidence}; return P({query}=true).",
    "What is the true-state posterior of {query} with observations {evidence}?",
)
CONF_CPT_TEMPLATES = (
    "Under assignment {conditions}, true {child} receives probability {p}.",
    "Determine the true likelihood of {child} for state {conditions}; value {p}.",
)
CONF_Q_TEMPLATES = (
    "Evaluate the posterior that {query} is true after {evidence}.",
    "Given observations {evidence}, quantify the probability of true {query}.",
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-dir", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()

    tokenizer = AutoTokenizer.from_pretrained(args.model_dir, local_files_only=True)
    records = []
    examples = [("typed_record", text) for text in BASE_EXAMPLES]
    aliases = [alias for role in ALIAS_BANK for alias in role]
    for alias in aliases:
        examples.extend((("alias_target", f"type:qe; evidence:none; query:{alias}=true"),
                         ("alias_target", f"type:cpt; child:{alias}; parents:none; p:true=0.80")))
    for index, template in enumerate(FIT_CPT_TEMPLATES + DEV_CPT_TEMPLATES + CONF_CPT_TEMPLATES):
        examples.append(("language_template", template.format(child="granite", p="0.80", conditions="falcon is true")))
    for index, template in enumerate(FIT_Q_TEMPLATES + DEV_Q_TEMPLATES + CONF_Q_TEMPLATES):
        examples.append(("language_template", template.format(evidence="falcon is true", query="granite")))
    for category, text in examples:
        ids = tokenizer(text, return_tensors="pt")["input_ids"][0].tolist()
        decoded = tokenizer.decode(ids, skip_special_tokens=True)
        has_unk = tokenizer.unk_token_id in ids
        records.append({
            "category": category,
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
        "alias_count": len(aliases),
        "target_alias_probes": 2 * len(aliases),
        "pass": all(r["exact_round_trip"] and not r["contains_unknown_token"] for r in records),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"pass": result["pass"], "examples": len(records), "output": str(args.output)}))
    if not result["pass"]:
        raise SystemExit("TOKENIZER_PREFLIGHT_FAIL")


if __name__ == "__main__":
    main()
