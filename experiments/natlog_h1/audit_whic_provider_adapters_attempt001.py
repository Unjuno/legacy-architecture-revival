"""Execute the preregistered data-free NatLog provider adapter checks."""
from __future__ import annotations
import json
import hashlib
import time
from pathlib import Path
import numpy as np

from experiments.natlog_h1.provider_interface_mechanics import Evidence, Query
import experiments.natlog_h1.whic_provider_adapters as adapters
from experiments.natlog_h1.whic_provider_adapters import (
    DirectionalHead, WHiCRow, WordNetNounProvider,
)

ROOT = Path(__file__).resolve().parents[2]
DB = Path("/tmp/legacy-wn30/dict")
EXPECTED = [
    ("sparrow", "bird", Evidence.LEFT_ENTAILS_RIGHT),
    ("bird", "sparrow", Evidence.RIGHT_ENTAILS_LEFT),
    ("salmon", "fish", Evidence.LEFT_ENTAILS_RIGHT),
    ("fish", "salmon", Evidence.RIGHT_ENTAILS_LEFT),
    ("dolphin", "mammal", Evidence.LEFT_ENTAILS_RIGHT),
    ("mammal", "dolphin", Evidence.RIGHT_ENTAILS_LEFT),
    ("robin", "bird", Evidence.LEFT_ENTAILS_RIGHT),
    ("bird", "robin", Evidence.RIGHT_ENTAILS_LEFT),
    ("legacy_unseen_wn_audit_probe_2026", "fish", Evidence.OOV),
]


def main():
    start = time.perf_counter()
    wn = WordNetNounProvider(DB)
    wn_rows = []
    for left, right, expected in EXPECTED:
        observed = wn.classify(left, right)
        wn_rows.append({"left": left, "right": right, "expected": expected.value,
                        "observed": observed.value, "pass": observed == expected})

    rows = [WHiCRow(f"the token{i} was seen near item{i}", f"token{i}",
                    f"a target{i} appeared beside object{i}", f"target{i}", i % 2)
            for i in range(256)]
    c_heads = [DirectionalHead("tfidf").fit_tfidf(rows, seed=seed) for seed in range(7301, 7306)]
    c_head = c_heads[0]
    c_query = Query("token0", rows[0].context_left, "target1", rows[0].context_right)
    c_evidence = c_head(c_query)
    mini_x = np.random.default_rng(7301).normal(size=(256, 768)).astype(np.float32)
    b_heads = [DirectionalHead("minilm").fit_minilm(mini_x, [r.label for r in rows], seed=seed)
               for seed in range(7301, 7306)]
    b_head = b_heads[0]
    mini_labels = b_head.model.predict(mini_x)
    b_swapped = np.concatenate((mini_x[:1, 384:], mini_x[:1, :384]), axis=1)
    b_direct = int(b_head.model.predict(mini_x[:1])[0])
    b_reverse = int(b_head.model.predict(b_swapped)[0])
    mini_calls = []
    adapters.miniLM_pair_features = lambda tokenizer, encoder, rows, **kwargs: (
        mini_calls.append((rows[0].target_left, rows[0].target_right)) or mini_x[:1].copy())
    b_head.tokenizer, b_head.encoder = object(), object()
    b_evidence = b_head(Query("token0", rows[0].context_left, "target0", rows[0].context_right))
    def model_digest(head):
        return hashlib.sha256(head.model.coef_.tobytes() + head.model.intercept_.tobytes()).hexdigest()
    b_hashes, c_hashes = [model_digest(h) for h in b_heads], [model_digest(h) for h in c_heads]
    learned = {
        "C_tfidf": {"rows": len(rows), "vocabulary_size": len(c_head.vectorizer.vocabulary_),
                    "fit_iterations_by_seed": [int(h.model.n_iter_[0]) for h in c_heads],
                    "coefficient_hashes": c_hashes, "unique_coefficient_hashes": len(set(c_hashes)),
                    "query_evidence": c_evidence.value,
                    "evidence_valid": c_evidence in {Evidence.LEFT_ENTAILS_RIGHT, Evidence.RIGHT_ENTAILS_LEFT,
                                                       Evidence.AMBIGUOUS, Evidence.FALLBACK_REQUIRED}},
        "B_minilm_head": {"feature_shape": list(mini_x.shape), "finite_coefficients": all(np.isfinite(h.model.coef_).all() for h in b_heads),
                          "prediction_count": len(mini_labels), "binary_predictions": set(map(int, mini_labels)) <= {0, 1},
                          "fit_iterations_by_seed": [int(h.model.n_iter_[0]) for h in b_heads],
                          "coefficient_hashes": b_hashes, "unique_coefficient_hashes": len(set(b_hashes)),
                          "direct_prediction": b_direct, "reverse_feature_prediction": b_reverse,
                          "observed_direction_calls": mini_calls,
                          "exactly_two_swapped_calls": mini_calls == [("token0", "target0"), ("target0", "token0")],
                          "query_evidence": b_evidence.value,
                          "evidence_valid": b_evidence in {Evidence.LEFT_ENTAILS_RIGHT, Evidence.RIGHT_ENTAILS_LEFT,
                                                           Evidence.AMBIGUOUS, Evidence.FALLBACK_REQUIRED}}
    }
    status = ("PASS_DATA_FREE_PROVIDER_ADAPTERS" if all(r["pass"] for r in wn_rows)
              and all(x["evidence_valid"] for x in learned.values())
              and learned["B_minilm_head"]["finite_coefficients"]
              and learned["B_minilm_head"]["binary_predictions"]
              and learned["B_minilm_head"]["unique_coefficient_hashes"] >= 2
              and learned["C_tfidf"]["unique_coefficient_hashes"] >= 2
              and max(learned["B_minilm_head"]["fit_iterations_by_seed"]) < 2_000
              and max(learned["C_tfidf"]["fit_iterations_by_seed"]) < 2_000
              and learned["B_minilm_head"]["exactly_two_swapped_calls"] else "FAIL")
    print(json.dumps({"status": status, "registered_plan": "research/NATLOG_PROVIDER_ADAPTER_AMENDMENT_001_20261210.md",
                      "wordnet_existing_registered_cases": wn_rows, "learned_synthetic_checks": learned,
                      "whic_fracas_payload_accessed": False, "wordnet_example_sentences_used": False,
                      "new_lexical_queries_added": False, "miniLM_encoder_loaded": False,
                      "synthetic_fit_only": True, "seconds": time.perf_counter() - start},
                     indent=2, sort_keys=True))
    if status != "PASS_DATA_FREE_PROVIDER_ADAPTERS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
