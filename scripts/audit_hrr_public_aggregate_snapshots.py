#!/usr/bin/env python3
"""Cross-check only the authors' public aggregate JSON snapshots; no rows/models."""
from __future__ import annotations

import json
import math
import statistics
from pathlib import Path


ROOT = Path("results/hrr_zero_shot_paper_source_audit_20261226_attempt002")
SEEDS = (1, 2, 3, 4, 42)


def close(a: float, b: float, tol: float = 1e-12) -> bool:
    return math.isclose(a, b, rel_tol=0.0, abs_tol=tol)


def main() -> None:
    final = json.loads((ROOT / "author_final_aggregates.json").read_text())
    probes = {
        seed: json.loads((ROOT / f"author_hop2_seed_{seed}.json").read_text())
        for seed in SEEDS
    }
    assert final["test_n"] == 20466
    assert close(final["real_full"]["mrr"]["mean"], 0.3574625509171848)
    assert close(final["fhrr_full"]["mrr"]["mean"], 0.3502898415441703)
    assert close(final["chance"], 1 / 14778)
    assert 14541 + 237 == 14778
    assert all(probes[s]["vocab"] == 14778 for s in SEEDS)
    assert all(probes[s]["n_zeroshot"] == 69855 for s in SEEDS)
    assert all(probes[s]["n_hop2_unique_queries"] == 200 for s in SEEDS)

    metrics = {}
    for model in ("real_hrr", "fhrr"):
        values = [probes[s][model]["hop2_true_mid_atomic"]["top1"] for s in SEEDS]
        metrics[model] = {
            "seeds": list(SEEDS),
            "n_per_seed": 200,
            "top1": values,
            "mean": statistics.mean(values),
            "population_sd": statistics.pstdev(values),
            "sample_sd": statistics.stdev(values),
        }
    assert close(metrics["real_hrr"]["mean"], 0.07)
    assert close(metrics["fhrr"]["mean"], 0.126)
    out = {
        "status": "PASS_SAVED_AGGREGATES_MATCH_PAPER_ROUNDED_VALUES",
        "scope": "author-saved aggregates only; no raw rows, model, or replay",
        "test_mrr": {
            "real_hrr": final["real_full"]["mrr"],
            "fhrr": final["fhrr_full"]["mrr"],
        },
        "saved_chance": final["chance"],
        "paper_entity_count": 14541,
        "paper_relation_count": 237,
        "code_candidate_count": 14778,
        "entity_only_chance": 1 / 14541,
        "hop2": metrics,
    }
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
