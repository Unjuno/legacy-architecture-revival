#!/usr/bin/env python3
"""Data-free tokenizer compatibility check for registered aliases/templates."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from transformers import AutoTokenizer
from build_development import ALIAS_BANK, FIT_CPT_TEMPLATES, DEV_CPT_TEMPLATES, FIT_Q_TEMPLATES, DEV_Q_TEMPLATES


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tokenizer-dir", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    tok = AutoTokenizer.from_pretrained(args.tokenizer_dir, local_files_only=True)
    aliases = [name for role in ALIAS_BANK for name in role]
    probes = list(aliases)
    conditions = "cobalt is true and puffin is false"
    evidence = conditions
    for template in FIT_CPT_TEMPLATES + DEV_CPT_TEMPLATES:
        probes.append(template.format(child="cobalt", p="0.70", conditions=conditions))
    for template in FIT_Q_TEMPLATES + DEV_Q_TEMPLATES:
        probes.append(template.format(evidence=evidence, query="puffin"))
    failures = []
    for text in probes:
        ids = tok(text, add_special_tokens=False)["input_ids"]
        if tok.unk_token_id in ids or tok.decode(ids, skip_special_tokens=True) != text:
            failures.append(text)
    report = {
        "status": "PASS_TOKENIZER_PREFLIGHT" if not failures else "FAIL_TOKENIZER_PREFLIGHT",
        "alias_count": len(aliases), "template_probe_count": len(probes)-len(aliases),
        "probe_count": len(probes), "unknown_or_roundtrip_failures": failures,
        "tokenizer_files": {name: sha(args.tokenizer_dir/name) for name in ("spiece.model", "tokenizer.json")
                            if (args.tokenizer_dir/name).is_file()},
        "task_data_created_or_accessed": False,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps(report, indent=2, sort_keys=True))
    if failures:
        raise SystemExit("TOKENIZER_COMPATIBILITY_FAILED")

if __name__ == "__main__":
    main()
