#!/usr/bin/env python3
"""Apply R82's frozen development continuation gate to six route/seed replays."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

EXPECTED = {(m, s) for m in ("A_direct", "B_typed_ir") for s in (101, 113, 127)}

def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verification", action="append", required=True,
                    help="METHOD:SEED:/path/to/independent_verification.json; provide all six cells")
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--data-manifest", type=Path, required=True)
    args = ap.parse_args()
    cells = {}
    raw_verifications = {}
    manifest = json.loads(args.data_manifest.read_text())
    if manifest.get("stage") != "DEVELOPMENT_ONLY" or manifest.get("confirmation_created") is not False:
        raise SystemExit("INVALID_OR_UNEXPECTED_DATA_STAGE")
    expected_data_hash = sha(args.data_manifest.read_bytes())
    for spec in args.verification:
        method, seed, path = spec.split(":", 2)
        key = (method, int(seed))
        if key not in EXPECTED or key in cells:
            raise SystemExit(f"INVALID_OR_DUPLICATE_CELL:{key}")
        p = Path(path)
        value = json.loads(p.read_text())
        summary = value.get("summary", {})
        if summary.get("status") != "INDEPENDENT_ROUTE_REPLAY_COMPLETE":
            raise SystemExit(f"VERIFICATION_NOT_COMPLETE:{key}")
        if (summary.get("method"), summary.get("seed")) != key:
            raise SystemExit(f"CELL_ID_MISMATCH:{key}")
        if (summary.get("data_manifest_sha256") != expected_data_hash
                or summary.get("stage") != "DEVELOPMENT_ONLY"
                or summary.get("confirmation_created") is not False):
            raise SystemExit(f"VERIFICATION_DATA_PROVENANCE_MISMATCH:{key}")
        cells[key] = {"summary": summary, "verification_sha256": sha(p.read_bytes())}
        raw_verifications[key] = value
    if set(cells) != EXPECTED:
        missing = sorted(EXPECTED - set(cells))
        # The gate is conjunctive: any observed B seed below its validity
        # threshold makes DEVELOPMENT_ADEQUACY_PASS impossible. Preserve the
        # partial evidence explicitly rather than requiring wasteful runs.
        failed_b = {str(seed): summary["solver_validity"] for (method, seed), cell in cells.items()
                    if method == "B_typed_ir"
                    for summary in [cell["summary"]]
                    if summary.get("solver_validity") is not None and summary["solver_validity"] < 0.95}
        if failed_b:
            partial = {
                "study": "R82 budgeted order-invariant typed-record H1 screen",
                "stage": "DEVELOPMENT_ONLY",
                "status": "FAIL_ADEQUACY",
                "gate_scope": "PARTIAL_DEVELOPMENT_SCREEN; full six-cell aggregate not run",
                "reason": "A frozen conjunctive per-B-seed validity criterion has failed; no additional seed can reverse the observed failed seed.",
                "observed_B_seed_solver_validity": failed_b,
                "missing_cells": [[m, s] for m, s in missing],
                "H1_confirmation": "NOT_RUN", "H2": "NOT_TESTED", "H3": "NOT_TESTED",
                "confirmation_created": False, "confirmation_scored": False,
                "data_manifest_sha256": expected_data_hash,
                "verification_sha256": {f"{m}_{s}": cell["verification_sha256"]
                                         for (m, s), cell in sorted(cells.items())},
                "partial_cells": {f"{m}_{s}": cell["summary"] for (m, s), cell in sorted(cells.items())},
                "interpretation_limit": "synthetic-only partial development gate; no confirmation or architecture-wide claim",
            }
            args.output.parent.mkdir(parents=True, exist_ok=True)
            tmp = args.output.with_suffix(args.output.suffix + ".tmp")
            tmp.write_text(json.dumps(partial, indent=2, sort_keys=True) + "\n")
            tmp.replace(args.output)
            print(json.dumps(partial, indent=2, sort_keys=True))
            return
        raise SystemExit(f"ALL_SIX_ROUTE_SEEDS_REQUIRED; missing={missing}")

    seeds = (101, 113, 127)
    a = [cells[("A_direct", s)]["summary"] for s in seeds]
    b = [cells[("B_typed_ir", s)]["summary"] for s in seeds]
    oracle_exact = all(x["oracle_exact"] for x in a + b)
    b_validity_pass = all(x["solver_validity"] >= 0.95 for x in b)
    a_mean = sum(x["numeric_accuracy"] for x in a) / len(a)
    b_mean = sum(x["numeric_accuracy"] for x in b) / len(b)
    delta_pp = 100 * (b_mean - a_mean)
    adequacy = oracle_exact and b_validity_pass and b_mean >= 0.50 and delta_pp >= 5.0
    per_seed = {}
    for seed, aa, bb in zip(seeds, a, b):
        per_seed[str(seed)] = {
            "A_accuracy": aa["numeric_accuracy"], "A_validity": aa["solver_validity"],
            "B_accuracy": bb["numeric_accuracy"], "B_validity": bb["solver_validity"],
            "B_minus_A_pp": 100 * (bb["numeric_accuracy"] - aa["numeric_accuracy"]),
        }
    # Hierarchical paired bootstrap: resample model seeds, then development
    # networks within each selected seed, retaining every QE within a network.
    cluster_delta = {}
    for seed in seeds:
        a_rows = raw_verifications[("A_direct", seed)]["per_query"]
        b_rows = raw_verifications[("B_typed_ir", seed)]["per_query"]
        paired = {}
        for row_a, row_b in zip(a_rows, b_rows):
            if (row_a["network_id"], row_a["record_index"]) != (row_b["network_id"], row_b["record_index"]):
                raise SystemExit(f"PAIRED_QUERY_ORDER_MISMATCH:{seed}")
            paired.setdefault(row_a["network_id"], []).append(int(row_b["correct"]) - int(row_a["correct"]))
        if len(paired) != 16 or any(len(rows) != 64 for rows in paired.values()):
            raise SystemExit(f"PAIRED_CLUSTER_SHAPE_MISMATCH:{seed}")
        cluster_delta[seed] = np.array([np.mean(paired[n]) for n in sorted(paired)], dtype=np.float64)
    rng = np.random.default_rng(20261226)
    bootstrap = np.empty(10000, dtype=np.float64)
    for draw in range(len(bootstrap)):
        selected_seeds = rng.choice(seeds, size=len(seeds), replace=True)
        seed_means = []
        for selected_seed in selected_seeds:
            clusters = cluster_delta[int(selected_seed)]
            selected_clusters = rng.choice(clusters, size=len(clusters), replace=True)
            seed_means.append(float(np.mean(selected_clusters)))
        bootstrap[draw] = float(np.mean(seed_means))
    ci_low, ci_high = np.quantile(bootstrap, [0.025, 0.975])
    cells_out = {}
    for label in ("seen_fit|seen_fit", "seen_fit|heldout_development",
                  "heldout_development|seen_fit", "heldout_development|heldout_development"):
        cells_out[label] = {
            method: {str(seed): cells[(method, seed)]["summary"]["by_novelty_cell"][label]
                     for seed in seeds}
            for method in ("A_direct", "B_typed_ir")
        }
    result = {
        "study": "R82 budgeted order-invariant typed-record H1 screen",
        "stage": "DEVELOPMENT_ONLY",
        "status": "DEVELOPMENT_ADEQUACY_PASS" if adequacy else "FAIL_ADEQUACY",
        "H1_confirmation": "ELIGIBLE_FOR_SEPARATE_FREEZE" if adequacy else "NOT_RUN",
        "H2": "NOT_TESTED", "H3": "NOT_TESTED",
        "oracle_exact_all_routes": oracle_exact,
        "all_B_seeds_solver_valid_ge_95pct": b_validity_pass,
        "A_mean_numeric_accuracy": a_mean,
        "B_mean_numeric_accuracy": b_mean,
        "B_minus_A_pp": delta_pp,
        "paired_B_minus_A_hierarchical_bootstrap_95pct_CI_pp": [100 * float(ci_low), 100 * float(ci_high)],
        "bootstrap_resamples": 10000, "bootstrap_seed": 20261226,
        "bootstrap_unit_order": "model seeds, then development network clusters; all 64 QEs per cluster retained",
        "B_mean_numeric_accuracy_ge_50pct": b_mean >= 0.50,
        "B_minus_A_ge_5pp": delta_pp >= 5.0,
        "per_seed": per_seed,
        "novelty_cells": cells_out,
        "verification_sha256": {f"{m}_{s}": cells[(m, s)]["verification_sha256"] for m, s in sorted(cells)},
        "data_manifest_sha256": expected_data_hash,
        "confirmation_created": False, "confirmation_scored": False,
        "interpretation_limit": "synthetic mechanics only; no natural-language, efficiency, H2/H3, or historical-cause claim",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.output.with_suffix(args.output.suffix + ".tmp")
    tmp.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    tmp.replace(args.output)
    print(json.dumps(result, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
