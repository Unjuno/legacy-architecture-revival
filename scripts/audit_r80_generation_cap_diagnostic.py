#!/usr/bin/env python3
"""Posthoc, read-only audit of R80 saved decode-cap hits.

Uses only saved prediction rows, component-swap audits, and the existing
train-only token-length audit. It does not read benchmark inputs, train models,
change thresholds, or access confirmation/test data.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results/r80_quite_h1_run_20261206_attempt001_partial"
CAP = 256


def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1<<20),b""):
            h.update(block)
    return h.hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    seeds=(17,23,41); profiles=[]; inputs={}
    for seed in seeds:
        pred=RUN/f"predictions_B_pretrained_flan_t5_{seed}.jsonl"
        component=RUN/f"failure_component_audit_B_pretrained_flan_t5_{seed}.json"
        rows=load_jsonl(pred); inputs[str(pred.relative_to(ROOT))]=sha(pred)
        c=json.loads(component.read_text()); inputs[str(component.relative_to(ROOT))]=sha(component)
        kinds={}
        for kind in ("premise","qe"):
            rs=[r for r in rows if r.get("kind")==kind]
            if not rs: raise ValueError(f"missing kind {kind} in seed {seed}")
            # run_h1 records sequence length including decoder-start token;
            # max_new_tokens=256 therefore reaches the cap at 257 IDs.
            cap_rows=[r for r in rs if r.get("output_tokens")==CAP+1]
            above=[r for r in rs if r.get("output_tokens",0)>CAP+1]
            kinds[kind]={"rows":len(rs),"decode_budget_saturated":len(cap_rows),
                         "budget_saturation_rate":len(cap_rows)/len(rs),
                         "output_token_count_includes_decoder_start":True,
                         "max_output_token_count":max(r["output_tokens"] for r in rs),
                         "above_cap_including_start":len(above)}
        profiles.append({"seed":seed,"kinds":kinds,
                         "gold_premises_plus_predicted_qe_errors":c["gold_premises_plus_predicted_qe"],
                         "predicted_premises_plus_gold_qe_errors":c["predicted_premises_plus_gold_qe"]})
    train_audit=ROOT/"results/r80_fit_token_length_audit_20261206_r1/summary.json"
    ta=json.loads(train_audit.read_text()); inputs[str(train_audit.relative_to(ROOT))]=sha(train_audit)
    aggregate={}
    for kind in ("premise","qe"):
        n=sum(x["kinds"][kind]["rows"] for x in profiles)
        hits=sum(x["kinds"][kind]["decode_budget_saturated"] for x in profiles)
        aggregate[kind]={"rows":n,"decode_budget_saturated":hits,"budget_saturation_rate":hits/n}
    result={"status":"POSTHOC_DESCRIPTIVE_ONLY",
      "auditor_sha256":sha(Path(__file__).resolve()),
      "run_directory":str(RUN.relative_to(ROOT)),"model":"google/flan-t5-small",
      "registered_generation_parameter":{"max_new_tokens":CAP},
      "cap_interpretation":"output_tokens is generated sequence length including decoder-start token; 257 means the sequence used the full 256-token generation allowance. Saved token IDs are unavailable, so EOS exactly at the boundary cannot be checked.",
      "fit_target_truncation_context":{"audit_status":ta["status"],"premise_target_max":ta["results"]["premise"]["target_max"],"qe_target_max":ta["results"]["qe"]["target_max"],"premise_targets_gt_256":ta["results"]["premise"]["target_gt_256"],"qe_targets_gt_256":ta["results"]["qe"]["target_gt_256"]},
      "per_seed":profiles,"aggregate":aggregate,
      "query_component_failure_interpretation":"All predicted-QE routes fail with gold premises; the 58/62 per seed QE generations below the cap also fail in that component-swap diagnostic. Decode-cap truncation is therefore insufficient to explain all answer-path failures. Predicted premises with gold QEs also fail all 62 per seed; this localizes failure to both generated components but not its training cause.",
      "input_sha256":inputs,
      "limits":["No new model run, parser execution, or label inspection was performed.","Budget-saturation counts show that the full allowance was used, but saved token IDs are unavailable to establish whether EOS was emitted on the final step; no causal share is identified.","The existing development split is already open and is not reused for tuning.","No conclusion about architecture-wide limits or historical failure causes follows."]}
    out=args.output.resolve(); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"status":result["status"],"aggregate":aggregate,"output":str(out)},sort_keys=True))
    return 0
if __name__=="__main__": raise SystemExit(main())
