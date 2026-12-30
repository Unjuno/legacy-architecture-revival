"""Independent structural verifier for the pinned MiniLM synthetic profile."""
import hashlib
import json
import sys
from pathlib import Path


EXPECTED_REV = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
EXPECTED_SHA = "53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db"


def main(path):
    d = json.loads(Path(path).read_text())
    assert d["status"] == "PASS_SYNTHETIC_MINILM_FEATURE_PROFILE_ONLY"
    assert d["model"]["revision"] == EXPECTED_REV
    assert d["model"]["sha256"] == EXPECTED_SHA
    assert d["model"]["bytes"] == 90_868_376
    assert d["pair_feature_shape"] == [12_000, 768]
    assert d["target_contexts_encoded"] == 24_000
    assert d["pair_feature_cache_bytes"] == 12_000 * 768 * 4
    assert len(d["batch_profiles"]) == 3
    assert [x["batch_size"] for x in d["batch_profiles"]] == [1, 8, 32]
    assert all(x["feature_shape"] == [192, 384] for x in d["batch_profiles"])
    assert d["feature_extraction_seconds_batch32"] > 0
    assert len(d["five_seed_head_fits"]) == 5
    assert all(x["coefficients_finite"] for x in d["five_seed_head_fits"])
    print(json.dumps({"status": "PASS_INDEPENDENT_MINILM_PROFILE_OUTPUT_AUDIT",
                      "model_sha256_matches": True,
                      "pair_features": d["pair_feature_shape"],
                      "contexts_encoded": d["target_contexts_encoded"],
                      "seed_fits": len(d["five_seed_head_fits"]),
                      "head_iteration_cap_reached_seeds": sum(x["n_iter"][0] >= 200 for x in d["five_seed_head_fits"])},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1])
